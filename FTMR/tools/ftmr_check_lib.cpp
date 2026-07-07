#include "ftmr_check_lib.hpp"

#include <cctype>
#include <fstream>
#include <iostream>
#include <sstream>
#include <utility>

#include "multitree_recolorability.hpp"

namespace FTMR::CLI {

ParseError::ParseError(const std::string& message) : std::runtime_error(message) {}

namespace {

class JsonParser {
 public:
  explicit JsonParser(std::string input) : input_(std::move(input)) {}

  JsonGraph ParseGraph() {
    JsonGraph graph;

    SkipWhitespace();
    Expect('{');

    bool saw_num_vertices = false;
    bool saw_edges = false;

    SkipWhitespace();
    if (TryConsume('}')) {
      throw ParseError("graph object must contain num_vertices and edges");
    }

    while (true) {
      std::string key = ParseString();
      SkipWhitespace();
      Expect(':');
      SkipWhitespace();

      if (key == "num_vertices" || key == "n") {
        graph.num_vertices = ParseInt();
        saw_num_vertices = true;
      } else if (key == "edges" || key == "arcs") {
        graph.edges = ParseEdgesArray();
        saw_edges = true;
      } else {
        SkipValue();
      }

      SkipWhitespace();
      if (TryConsume('}')) {
        break;
      }
      Expect(',');
      SkipWhitespace();
    }

    SkipWhitespace();
    if (!AtEnd()) {
      throw ParseError("unexpected trailing characters after graph object");
    }

    if (!saw_num_vertices) {
      throw ParseError("missing required field: num_vertices");
    }
    if (!saw_edges) {
      throw ParseError("missing required field: edges");
    }
    if (graph.num_vertices < 0) {
      throw ParseError("num_vertices must be non-negative");
    }

    for (const auto& edge : graph.edges) {
      if (edge.first < 0 || edge.first >= graph.num_vertices || edge.second < 0 ||
          edge.second >= graph.num_vertices) {
        std::ostringstream oss;
        oss << "edge endpoint out of range: [" << edge.first << "," << edge.second << "]";
        throw ParseError(oss.str());
      }
    }

    return graph;
  }

 private:
  std::string input_;
  std::size_t pos_ = 0;

  bool AtEnd() const { return pos_ >= input_.size(); }

  char Peek() const {
    if (AtEnd()) {
      throw ParseError("unexpected end of input");
    }
    return input_[pos_];
  }

  char Get() {
    char c = Peek();
    ++pos_;
    return c;
  }

  void SkipWhitespace() {
    while (!AtEnd() && std::isspace(static_cast<unsigned char>(input_[pos_]))) {
      ++pos_;
    }
  }

  bool TryConsume(char expected) {
    SkipWhitespace();
    if (!AtEnd() && input_[pos_] == expected) {
      ++pos_;
      return true;
    }
    return false;
  }

  void Expect(char expected) {
    SkipWhitespace();
    if (AtEnd() || input_[pos_] != expected) {
      std::ostringstream oss;
      oss << "expected '" << expected << "' at byte " << pos_;
      throw ParseError(oss.str());
    }
    ++pos_;
  }

  std::string ParseString() {
    SkipWhitespace();
    Expect('"');
    std::string out;

    while (true) {
      if (AtEnd()) {
        throw ParseError("unterminated JSON string");
      }
      char c = Get();
      if (c == '"') {
        break;
      }
      if (c == '\\') {
        if (AtEnd()) {
          throw ParseError("unterminated JSON escape sequence");
        }
        char escaped = Get();
        switch (escaped) {
          case '"': out.push_back('"'); break;
          case '\\': out.push_back('\\'); break;
          case '/': out.push_back('/'); break;
          case 'b': out.push_back('\b'); break;
          case 'f': out.push_back('\f'); break;
          case 'n': out.push_back('\n'); break;
          case 'r': out.push_back('\r'); break;
          case 't': out.push_back('\t'); break;
          case 'u':
            throw ParseError("unicode escapes are not supported");
          default:
            throw ParseError("invalid JSON escape sequence");
        }
      } else {
        out.push_back(c);
      }
    }

    return out;
  }

  int ParseInt() {
    SkipWhitespace();
    bool negative = false;
    if (!AtEnd() && input_[pos_] == '-') {
      negative = true;
      ++pos_;
    }
    if (AtEnd() || !std::isdigit(static_cast<unsigned char>(input_[pos_]))) {
      throw ParseError("expected integer");
    }

    long long value = 0;
    while (!AtEnd() && std::isdigit(static_cast<unsigned char>(input_[pos_]))) {
      value = value * 10 + (input_[pos_] - '0');
      if (value > 2147483647LL) {
        throw ParseError("integer value is too large");
      }
      ++pos_;
    }

    return negative ? -static_cast<int>(value) : static_cast<int>(value);
  }

  std::vector<std::pair<int, int>> ParseEdgesArray() {
    std::vector<std::pair<int, int>> edges;
    Expect('[');
    SkipWhitespace();
    if (TryConsume(']')) {
      return edges;
    }

    while (true) {
      edges.push_back(ParseEdgePair());
      SkipWhitespace();
      if (TryConsume(']')) {
        break;
      }
      Expect(',');
    }

    return edges;
  }

  std::pair<int, int> ParseEdgePair() {
    Expect('[');
    int u = ParseInt();
    Expect(',');
    int v = ParseInt();
    Expect(']');
    return {u, v};
  }

  void SkipValue() {
    SkipWhitespace();
    char c = Peek();
    if (c == '"') {
      (void)ParseString();
      return;
    }
    if (c == '{') {
      SkipObject();
      return;
    }
    if (c == '[') {
      SkipArray();
      return;
    }
    if (std::isdigit(static_cast<unsigned char>(c)) || c == '-') {
      (void)ParseInt();
      return;
    }
    if (StartsWith("true")) {
      pos_ += 4;
      return;
    }
    if (StartsWith("false")) {
      pos_ += 5;
      return;
    }
    if (StartsWith("null")) {
      pos_ += 4;
      return;
    }
    throw ParseError("unsupported JSON value");
  }

  void SkipObject() {
    Expect('{');
    SkipWhitespace();
    if (TryConsume('}')) {
      return;
    }
    while (true) {
      (void)ParseString();
      Expect(':');
      SkipValue();
      SkipWhitespace();
      if (TryConsume('}')) {
        return;
      }
      Expect(',');
    }
  }

  void SkipArray() {
    Expect('[');
    SkipWhitespace();
    if (TryConsume(']')) {
      return;
    }
    while (true) {
      SkipValue();
      SkipWhitespace();
      if (TryConsume(']')) {
        return;
      }
      Expect(',');
    }
  }

  bool StartsWith(const std::string& token) const {
    return input_.compare(pos_, token.size(), token) == 0;
  }
};

}  // namespace

JsonGraph ParseJsonGraph(const std::string& json) {
  return JsonParser(json).ParseGraph();
}

std::string JsonEscape(const std::string& s) {
  std::ostringstream out;
  for (unsigned char c : s) {
    switch (c) {
      case '"': out << "\\\""; break;
      case '\\': out << "\\\\"; break;
      case '\b': out << "\\b"; break;
      case '\f': out << "\\f"; break;
      case '\n': out << "\\n"; break;
      case '\r': out << "\\r"; break;
      case '\t': out << "\\t"; break;
      default:
        if (c < 0x20) {
          const char* hex = "0123456789abcdef";
          out << "\\u00" << hex[(c >> 4) & 0x0f] << hex[c & 0x0f];
        } else {
          out << c;
        }
    }
  }
  return out.str();
}

std::string ReadAll(std::istream& in) {
  std::ostringstream ss;
  ss << in.rdbuf();
  return ss.str();
}

std::string ReadFile(const std::string& path) {
  std::ifstream in(path);
  if (!in) {
    throw std::runtime_error("failed to open file: " + path);
  }
  return ReadAll(in);
}

ConditionResult RunFTMR(const JsonGraph& graph) {
  FTMR::MultitreeRecolorability checker(graph.edges, graph.num_vertices);
  ConditionResult result;
  result.CP = checker.CheckConditionCP();
  result.CV = checker.CheckConditionCV();
  result.NCE = checker.CheckConditionNCE();
  return result;
}

std::string FormatErrorJson(const std::string& code, const std::string& message) {
  std::ostringstream out;
  out << "{"
      << "\"ok\":false,"
      << "\"error\":{"
      << "\"code\":\"" << JsonEscape(code) << "\","
      << "\"message\":\"" << JsonEscape(message) << "\""
      << "}"
      << "}";
  return out.str();
}

std::string FormatResultJson(const JsonGraph& graph, const ConditionResult& result) {
  std::ostringstream out;
  out << "{"
      << "\"ok\":true,"
      << "\"input_format\":\"directed-edge-list-json\","
      << "\"num_vertices\":" << graph.num_vertices << ","
      << "\"num_edges\":" << graph.edges.size() << ","
      << "\"conditions\":{"
      << "\"CP\":" << (result.CP ? "true" : "false") << ","
      << "\"CV\":" << (result.CV ? "true" : "false") << ","
      << "\"NCE\":" << (result.NCE ? "true" : "false")
      << "},"
      << "\"accepted\":" << (result.Accepted() ? "true" : "false")
      << "}";
  return out.str();
}

void PrintUsage(std::ostream& os) {
  os << "Usage:\n"
     << "  ftmr_check --json '{\"num_vertices\":3,\"edges\":[[0,1],[1,2]]}'\n"
     << "  ftmr_check --json-file graph.json\n"
     << "  ftmr_check --stdin < graph.json\n"
     << "\n"
     << "Input format: directed edge-list JSON\n"
     << "Input JSON schema:\n"
     << "  {\"num_vertices\": <non-negative integer>, \"edges\": [[u,v], ...]}\n"
     << "\n"
     << "Aliases accepted: n for num_vertices, arcs for edges.\n";
}

int CheckJsonString(const std::string& json, std::ostream& out) {
  try {
    JsonGraph graph = ParseJsonGraph(json);
    ConditionResult result = RunFTMR(graph);
    out << FormatResultJson(graph, result) << std::endl;
    return 0;
  } catch (const ParseError& e) {
    out << FormatErrorJson("INVALID_JSON_GRAPH", e.what()) << std::endl;
    return 2;
  } catch (const std::exception& e) {
    out << FormatErrorJson("FTMR_ERROR", e.what()) << std::endl;
    return 3;
  }
}

}  // namespace FTMR::CLI
