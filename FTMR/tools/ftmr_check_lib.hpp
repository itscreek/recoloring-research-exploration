#pragma once

#include <iosfwd>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace FTMR::CLI {

struct JsonGraph {
  int num_vertices = -1;
  std::vector<std::pair<int, int>> edges;
};

struct ConditionResult {
  bool CP = false;
  bool CV = false;
  bool NCE = false;

  bool Accepted() const { return CP && CV && NCE; }
};

class ParseError : public std::runtime_error {
 public:
  explicit ParseError(const std::string& message);
};

JsonGraph ParseJsonGraph(const std::string& json);
std::string JsonEscape(const std::string& s);
std::string ReadAll(std::istream& in);
std::string ReadFile(const std::string& path);

ConditionResult RunFTMR(const JsonGraph& graph);

std::string FormatErrorJson(const std::string& code, const std::string& message);
std::string FormatResultJson(const JsonGraph& graph, const ConditionResult& result);

void PrintUsage(std::ostream& os);
int CheckJsonString(const std::string& json, std::ostream& out);

}  // namespace FTMR::CLI
