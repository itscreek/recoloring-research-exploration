#include <iostream>
#include <string>

#include "ftmr_check_lib.hpp"

int main(int argc, char** argv) {
  if (argc == 2 && std::string(argv[1]) == "--help") {
    FTMR::CLI::PrintUsage(std::cout);
    return 0;
  }

  if (argc == 3 && std::string(argv[1]) == "--json") {
    return FTMR::CLI::CheckJsonString(argv[2], std::cout);
  }

  if (argc == 3 && std::string(argv[1]) == "--json-file") {
    try {
      return FTMR::CLI::CheckJsonString(FTMR::CLI::ReadFile(argv[2]), std::cout);
    } catch (const std::exception& e) {
      std::cout << FTMR::CLI::FormatErrorJson("FILE_READ_ERROR", e.what()) << std::endl;
      return 4;
    }
  }

  if (argc == 2 && std::string(argv[1]) == "--stdin") {
    return FTMR::CLI::CheckJsonString(FTMR::CLI::ReadAll(std::cin), std::cout);
  }

  FTMR::CLI::PrintUsage(std::cerr);
  return 1;
}
