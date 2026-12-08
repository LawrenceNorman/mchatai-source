// eval.swift — Scores AI News topic chips against hand-labeled headlines (Phase NR.5).
//
// Uses the same rule as the app's NewsTopicMatcher (mchatai_macOS/…/AINews/
// NewsTopicMatcher.swift): a story is in a topic when a keyword is in its
// title, or two different keywords are in its summary (word start; under five
// letters = whole word), OR (hybrid topics) its Apple sentence embedding
// scores at the topic's threshold against the topic's examples.
// KEEP keywordMatch/keywordHits/tokens IN STEP WITH THE APP.
//
// For each topic it reports keyword-only precision/recall, the keywords that
// caused wrong hits, and the lowest threshold at which keyword+embedding stays
// at the precision target at every threshold above it. A topic that cannot
// reach the target with the embedding on should ship `mode: keywords`.
//
//   swiftc -O eval.swift -o /tmp/topic-eval && /tmp/topic-eval \
//     [--labeled labeled.json] [--topics ../../topics.json] [--target 0.85]
//     [--summaries snapshot.json]   # adds collect.py summaries, as the app sees them
//     [--show <topic>]              # list that topic's wrong and missed headlines
//     [--current]                   # score the thresholds topics.json has now

import Foundation
import NaturalLanguage

struct Topic: Decodable { let id: String; let keywords: [String]; let examples: [String]; let threshold: Double?; let mode: String? }
struct Catalog: Decodable { struct D: Decodable { let threshold: Double?; let mode: String? }; let defaults: D?; let topics: [Topic] }
struct Labeled: Decodable {
    struct H: Decodable { let id: String; let title: String; let topics: [String]; let maybe: [String]? }
    let headlines: [H]
}
struct Snap: Decodable { let id: String; let summary: String? }

func arg(_ name: String) -> String? {
    let a = CommandLine.arguments
    guard let i = a.firstIndex(of: name), i + 1 < a.count else { return nil }
    return a[i + 1]
}
let here = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
func read<T: Decodable>(_ path: String, _: T.Type) -> T {
    let url = path.hasPrefix("/") ? URL(fileURLWithPath: path) : here.appendingPathComponent(path)
    do { return try JSONDecoder().decode(T.self, from: Data(contentsOf: url)) }
    catch { fatalError("\(path): \(error)") }
}

let labeled = read(arg("--labeled") ?? "labeled.json", Labeled.self)
let catalog = read(arg("--topics") ?? "../../topics.json", Catalog.self)
let target = Double(arg("--target") ?? "0.85")!
var summaries: [String: String] = [:]
if let s = arg("--summaries") { for r in read(s, [Snap].self) { summaries[r.id] = r.summary } }
let show = arg("--show")
let current = CommandLine.arguments.contains("--current")

// ── Same as NewsTopicMatcher ────────────────────────────────────────────────
func tokens(_ text: String) -> String {
    text.lowercased()
        .components(separatedBy: CharacterSet.alphanumerics.union(CharacterSet(charactersIn: "&+")).inverted)
        .filter { !$0.isEmpty }
        .joined(separator: " ")
}
func keywordHits(_ topic: Topic, _ text: String) -> [String] {
    let haystack = " " + tokens(text) + " "
    return topic.keywords.filter { keyword in
        let k = tokens(keyword)
        return !k.isEmpty && haystack.contains(" " + k + (k.count < 5 ? " " : ""))
    }
}
func unit(_ v: [Double]) -> [Double] { let n = sqrt(v.reduce(0) { $0 + $1 * $1 }); return n > 0 ? v.map { $0 / n } : v }
func dot(_ a: [Double], _ b: [Double]) -> Double { zip(a, b).reduce(0) { $0 + $1.0 * $1.1 } }
/// Same as NewsTopicMatcher.keywordMatch: one keyword in the title, or two
/// different keywords in the summary. → the keywords that decided it.
func keywordMatch(_ topic: Topic, _ h: Labeled.H) -> [String] {
    let inTitle = keywordHits(topic, h.title)
    if !inTitle.isEmpty { return inTitle }
    let inSummary = keywordHits(topic, String((summaries[h.id] ?? "").prefix(200)))
    return inSummary.count >= 2 ? inSummary : []
}
func text(_ h: Labeled.H) -> String {
    guard let s = summaries[h.id], !s.isEmpty else { return h.title }
    return h.title + ". " + s.prefix(200)
}

guard let embedding = NLEmbedding.sentenceEmbedding(for: .english) else { fatalError("No English sentence embedding on this Mac") }
let vectors = labeled.headlines.map { embedding.vector(for: text($0)).map(unit) }

func pct(_ x: Double) -> String { x.isNaN ? "  — " : String(format: "%3.0f%%", x * 100) }
func pr(_ predicted: [Bool], _ yes: [Bool], _ maybe: [Bool]) -> (p: Double, r: Double, tp: Int, fp: Int, fn: Int) {
    var tp = 0, fp = 0, fn = 0
    for i in predicted.indices where !maybe[i] {
        if predicted[i] && yes[i] { tp += 1 } else if predicted[i] { fp += 1 } else if yes[i] { fn += 1 }
    }
    return (tp + fp == 0 ? .nan : Double(tp) / Double(tp + fp), tp + fn == 0 ? .nan : Double(tp) / Double(tp + fn), tp, fp, fn)
}

print("\(labeled.headlines.count) headlines\(summaries.isEmpty ? " (titles only)" : " (+ summaries)"), target precision \(pct(target))\n")
print("topic       pos │ keywords        P    R  wrong-hit keywords │ suggested    P    R   (fp) │ current  P    R")
var suggestions: [(String, String)] = []
for topic in catalog.topics {
    let yes = labeled.headlines.map { $0.topics.contains(topic.id) }
    let maybe = labeled.headlines.map { ($0.maybe ?? []).contains(topic.id) }
    let kw = labeled.headlines.map { keywordMatch(topic, $0) }
    let kwPred = kw.map { !$0.isEmpty }
    let k = pr(kwPred, yes, maybe)
    var blame: [String: Int] = [:]
    for i in kw.indices where !yes[i] && !maybe[i] { for w in kw[i] { blame[w, default: 0] += 1 } }
    let blameText = blame.sorted { $0.value > $1.value }.prefix(3).map { "\($0.key.trimmingCharacters(in: .whitespaces))×\($0.value)" }.joined(separator: " ")

    let examples = topic.examples.compactMap { embedding.vector(for: $0) }.map(unit)
    let scores = vectors.map { v -> Double in guard let v, !examples.isEmpty else { return 0 }; return examples.map { dot(v, $0) }.max()! }
    func hybrid(_ t: Double) -> [Bool] { kwPred.indices.map { kwPred[$0] || scores[$0] >= t } }

    // Lowest threshold whose precision holds at every threshold above it.
    let grid = stride(from: 0.99, through: 0.40, by: -0.01).map { ($0 * 100).rounded() / 100 }
    var chosen: Double? = nil
    for t in grid {
        let h = pr(hybrid(t), yes, maybe)
        if h.p.isNaN || h.p >= target { chosen = t } else { break }
    }
    var line = topic.id.padding(toLength: 10, withPad: " ", startingAt: 0) + String(format: " %4d │ ", yes.filter { $0 }.count)
    line += "\(pct(k.p)) \(pct(k.r))  " + blameText.padding(toLength: 22, withPad: " ", startingAt: 0) + "│ "
    if let t = chosen, k.p.isNaN || k.p >= target {
        let h = pr(hybrid(t), yes, maybe)
        line += String(format: "hybrid %.2f ", t) + "\(pct(h.p)) \(pct(h.r)) (\(h.fp))".padding(toLength: 16, withPad: " ", startingAt: 0)
        suggestions.append((topic.id, String(format: "threshold %.2f", t)))
    } else {
        line += "keywords    \(pct(k.p)) \(pct(k.r)) (\(k.fp))".padding(toLength: 28, withPad: " ", startingAt: 0)
        suggestions.append((topic.id, k.p.isNaN || k.p >= target ? "mode keywords" : "mode keywords; prune keywords first"))
    }
    let t0 = topic.threshold ?? catalog.defaults?.threshold ?? 0.72
    let keywordsOnly = (topic.mode ?? catalog.defaults?.mode) == "keywords"
    let c = keywordsOnly ? k : pr(hybrid(t0), yes, maybe)
    line += "│ \(keywordsOnly ? "kw  " : String(format: "%.2f", t0)) \(pct(c.p)) \(pct(c.r))"
    print(line)

    if show == topic.id {
        let t = current ? t0 : (chosen ?? 1.01)
        let predicted = keywordsOnly && current ? kwPred : hybrid(t)
        print(String(format: "  at %.2f:", t))
        for i in labeled.headlines.indices where !maybe[i] && predicted[i] != yes[i] {
            let why = kw[i].isEmpty ? String(format: "emb %.2f", scores[i]) : "kw " + kw[i].joined(separator: ",")
            print("   \(yes[i] ? "MISSED" : "WRONG ") \(why.padding(toLength: 14, withPad: " ", startingAt: 0)) \(labeled.headlines[i].title.prefix(90))")
        }
    }
}
print("\nSuggested:")
for (id, s) in suggestions { print("  \(id): \(s)") }
