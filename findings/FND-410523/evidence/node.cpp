#include <bech32.h>
#include <iostream>
#include <string>
#include <cstdio>
int main() { std::string l; while (std::getline(std::cin, l)) { std::string s; for (size_t i = 0; i + 1 < l.size(); i += 2) s.push_back((char)std::stoi(l.substr(i, 2), nullptr, 16));
  auto r = bech32::Decode(s); std::string h; char b[3]; for (unsigned char c : r.hrp) { snprintf(b, 3, "%02x", c); h += b; }
  std::cout << (int)r.encoding << ' ' << (h.empty() ? "-" : h) << ' ' << r.data.size() << '\n'; } }
