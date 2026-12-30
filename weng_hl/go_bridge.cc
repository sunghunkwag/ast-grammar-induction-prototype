// Adapter to Weng's pinned 6.3 selected engine. No changes to its search or rules.
// The client can only rerank moves with positive root visits.
#include "solution.h"
#include <fstream>
#include <iomanip>
#include <iostream>

namespace {
using namespace go19;

int best_move(const task::Counts& n) {
    int p = int(std::max_element(n.begin(), n.end()) - n.begin());
    if (!n[p]) throw std::runtime_error("empty search");
    return p;
}

void rows(const learner::Node& root, const task::Counts& cheap,
          const task::Counts& deep, int ply, int target) {
    std::cout << "position " << ply << ' ' << target << ' ' << deep[target] << '\n';
    // Keep the same tie break as the upstream GTP player.
    for (int p = 0; p < extent; ++p) {
        if (cheap[p] <= 0) continue;
        for (int i = 0; i < root.k; ++i) {
            const auto& e = root.e[i];
            if (e.p != p) continue;
            std::cout << p << ' ' << deep[p] << ' ' << cheap[p] << ' '
                      << e.prior << ' ' << e.sum / std::max(1, e.n) << ' '
                      << e.rsum / (1 + e.amaf) << ' ' << root.urgency(e) << ' '
                      << e.area / std::max(1, root.n) << '\n';
            break;
        }
    }
    std::cout << "end\n" << std::flush;
}

void run(char** args) {
    std::ifstream in(args[1], std::ios::binary);
    learner::Model model;
    model.load(in);
    if (!in || model.lograte.empty()) throw std::runtime_error("bad policy file");
    const auto seed = std::stoull(args[2]);
    const int budget = std::stoi(args[3]), deep = std::stoi(args[4]);
    const int stride_plies = std::stoi(args[5]), side_to_rank = std::stoi(args[6]);
    if (budget < 1 || budget > 3072 || deep < 0 || deep > 3072 ||
        stride_plies <= 0 || side_to_rank < 0 || side_to_rank > 2)
        throw std::runtime_error("invalid budgets or side");
    Board b;
    History history{};
    learner::Player black(model, seed), white(model, mix(seed + 1));
    long long cheap_cost = 0, deep_cost = 0;
    std::cout << std::setprecision(9);
    while (!b.done() && b.ply < limit) {
        auto& player = b.us() == 1 ? black : white;
        task::Counts count{};
        cheap_cost += player.search(b, history, budget, count);
        int p = best_move(count);
        // Keep forced passes and single-move positions untouched.
        if (p && std::count_if(count.begin(), count.end(), [](int n){return n>0;}) > 1) {
            const bool client = b.us() == side_to_rank;
            if (client) {
                rows(*player.tree, count, task::Counts{}, b.ply, 0);
                if (!(std::cin >> p) || p < 0 || p >= extent || !count[p])
                    throw std::runtime_error("invalid client move");
            }
            const bool sample = !side_to_rank && b.ply % stride_plies == int(seed % stride_plies);
            if (deep && (client || sample)) {
                // No tree or tactical memory is shared with the teacher.
                learner::Player teacher(model, mix(seed ^ (uint64_t(b.ply + 1) << 32)));
                task::Counts labels{};
                deep_cost += teacher.search(b, history, deep, labels);
                if (client) {
                    // Only the chosen move's reward is returned after commitment.
                    std::cout << "reward " << labels[p] << ' ' << labels[best_move(labels)]
                              << '\n' << std::flush;
                } else {
                    rows(*player.tree, count, labels, b.ply, best_move(labels));
                }
            }
        }
        if (!b.legal(p, history)) throw std::runtime_error("illegal move");
        b.play(p, history);
        black.advance(p);
        white.advance(p);
    }
    std::cout << "game " << b.done() << ' ' << b.ply << ' ' << b.area() - komi
              << ' ' << cheap_cost << ' ' << deep_cost << '\n';
}
}  // namespace

int main(int argc, char** argv) {
    if (argc != 7) return 2;
    try {
        run(argv);
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
