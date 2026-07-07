#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include "ftmr_check_lib.hpp"
#include "gtest/gtest.h"
#include "multitree_recolorability.hpp"

namespace FTMR::CLI {
namespace {

TEST(FTMRCheckTest, ParseCanonicalJson) {
  JsonGraph graph = ParseJsonGraph(
      R"json({"num_vertices":3,"edges":[[0,1],[1,2]]})json");

  ASSERT_EQ(3, graph.num_vertices);
  ASSERT_EQ(2U, graph.edges.size());
  EXPECT_EQ(std::make_pair(0, 1), graph.edges[0]);
  EXPECT_EQ(std::make_pair(1, 2), graph.edges[1]);
}

TEST(FTMRCheckTest, ParseAliases) {
  JsonGraph graph = ParseJsonGraph(R"json({"n":4,"arcs":[[0,2],[3,1]]})json");

  ASSERT_EQ(4, graph.num_vertices);
  ASSERT_EQ(2U, graph.edges.size());
  EXPECT_EQ(std::make_pair(0, 2), graph.edges[0]);
  EXPECT_EQ(std::make_pair(3, 1), graph.edges[1]);
}

TEST(FTMRCheckTest, ParseIgnoresUnknownFields) {
  JsonGraph graph = ParseJsonGraph(
      R"json({"metadata":{"name":"case-1","flags":[true,false,null]},"num_vertices":2,"edges":[[0,1]],"weight":7})json");

  ASSERT_EQ(2, graph.num_vertices);
  ASSERT_EQ(1U, graph.edges.size());
  EXPECT_EQ(std::make_pair(0, 1), graph.edges[0]);
}

TEST(FTMRCheckTest, ParseRejectsMissingNumVertices) {
  EXPECT_THROW(ParseJsonGraph(R"json({"edges":[[0,1]]})json"), ParseError);
}

TEST(FTMRCheckTest, ParseRejectsMissingEdges) {
  EXPECT_THROW(ParseJsonGraph(R"json({"num_vertices":2})json"), ParseError);
}

TEST(FTMRCheckTest, ParseRejectsNegativeNumVertices) {
  EXPECT_THROW(ParseJsonGraph(R"json({"num_vertices":-1,"edges":[]})json"), ParseError);
}

TEST(FTMRCheckTest, ParseRejectsOutOfRangeEdgeEndpoint) {
  EXPECT_THROW(ParseJsonGraph(R"json({"num_vertices":2,"edges":[[0,2]]})json"), ParseError);
}

TEST(FTMRCheckTest, ParseRejectsTrailingCharacters) {
  EXPECT_THROW(ParseJsonGraph(R"json({"num_vertices":2,"edges":[]} trailing)json"), ParseError);
}

TEST(FTMRCheckTest, JsonEscapeEscapesControlCharacters) {
  EXPECT_EQ("a\\\"b\\\\c\\nd", JsonEscape("a\"b\\c\nd"));
}

TEST(FTMRCheckTest, FormatResultJsonComputesAccepted) {
  JsonGraph graph;
  graph.num_vertices = 3;
  graph.edges = {{0, 1}, {1, 2}};

  ConditionResult accepted;
  accepted.CP = true;
  accepted.CV = true;
  accepted.NCE = true;

  std::string accepted_json = FormatResultJson(graph, accepted);
  EXPECT_NE(std::string::npos, accepted_json.find("\"ok\":true"));
  EXPECT_NE(std::string::npos, accepted_json.find("\"input_format\":\"directed-edge-list-json\""));
  EXPECT_NE(std::string::npos, accepted_json.find("\"num_vertices\":3"));
  EXPECT_NE(std::string::npos, accepted_json.find("\"num_edges\":2"));
  EXPECT_NE(std::string::npos, accepted_json.find("\"accepted\":true"));

  ConditionResult rejected = accepted;
  rejected.NCE = false;
  std::string rejected_json = FormatResultJson(graph, rejected);
  EXPECT_NE(std::string::npos, rejected_json.find("\"accepted\":false"));
}

TEST(FTMRCheckTest, FormatErrorJsonEscapesMessage) {
  std::string json = FormatErrorJson("BAD", "quote: \" and newline\n");

  EXPECT_NE(std::string::npos, json.find("\"ok\":false"));
  EXPECT_NE(std::string::npos, json.find("\"code\":\"BAD\""));
  EXPECT_NE(std::string::npos, json.find("quote: \\\" and newline\\n"));
}

TEST(FTMRCheckTest, CheckJsonStringReturnsParseErrorAsJson) {
  std::ostringstream out;
  int code = CheckJsonString(R"json({"num_vertices":2,"edges":[[0,2]]})json", out);

  EXPECT_EQ(2, code);
  EXPECT_NE(std::string::npos, out.str().find("\"ok\":false"));
  EXPECT_NE(std::string::npos, out.str().find("INVALID_JSON_GRAPH"));
}

TEST(FTMRCheckTest, RunFTMRMatchesMultitreeRecolorabilityAPI) {
  const std::vector<std::pair<int, int>> edges = {
      {0, 1}, {0, 2}, {2, 4}, {3, 2}, {4, 5}, {4, 6}, {7, 6}};
  JsonGraph graph;
  graph.num_vertices = 8;
  graph.edges = edges;

  ConditionResult cli_result = RunFTMR(graph);

  FTMR::MultitreeRecolorability direct(edges, 8);
  EXPECT_EQ(direct.CheckConditionCP(), cli_result.CP);
  EXPECT_EQ(direct.CheckConditionCV(), cli_result.CV);
  EXPECT_EQ(direct.CheckConditionNCE(), cli_result.NCE);
  EXPECT_EQ(cli_result.CP && cli_result.CV && cli_result.NCE, cli_result.Accepted());
}

}  // namespace
}  // namespace FTMR::CLI
