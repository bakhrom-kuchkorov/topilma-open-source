// Browser implementation of the Matcher 0.1.0 scoring rules.
// Vocabulary is supplied by build_demo.py from the Python module.
(function (root) {
  "use strict";
  function normalize(value) {
    return (value.normalize("NFKC").toLowerCase()
      .replace(/[‘’ʻʼ`´]/gu, "'").replace(/ё/gu, "е")
      .match(/[\p{L}\p{N}]+(?:'[\p{L}\p{N}]+)*/gu) || []).join(" ");
  }
  function createMatcher(vocabulary) {
    const stopwords = new Set(vocabulary.stopwords);
    function canonical(value, vocab) {
      const key = normalize(value);
      return Object.hasOwn(vocab, key) ? vocab[key] : key;
    }
    function equal(a, b, vocab) {
      const x = canonical(a, vocab), y = canonical(b, vocab);
      return x && y ? Number(x === y) : null;
    }
    function tokens(value) {
      return new Set(normalize(value).split(" ").filter(t => t && !stopwords.has(t))
        .map(t => Object.hasOwn(vocabulary.tokens, t) ? vocabulary.tokens[t] : t));
    }
    function description(a, b) {
      const x = tokens(a), y = tokens(b);
      if (!x.size || !y.size) return null;
      const overlap = [...x].filter(t => y.has(t)).length;
      return overlap / new Set([...x, ...y]).size;
    }
    function parseDate(s) {
      if (!s) return null;
      if (!/^\d{4}-\d{2}-\d{2}$/.test(s) || s.startsWith("0000")) throw Error("invalid_date");
      const time = Date.parse(s + "T00:00:00Z");
      if (!Number.isFinite(time) || new Date(time).toISOString().slice(0, 10) !== s) {
        throw Error("invalid_date");
      }
      return time;
    }
    function dateSimilarity(lost, found) {
      const a = parseDate(lost), b = parseDate(found);
      if (a === null || b === null) return null;
      const days = (b - a) / 86400000;
      return days >= 0 ? Math.max(0, 1 - days / 30) : 0;
    }
    function compare(lost, found) {
      if (!normalize(lost.category) || !normalize(found.category)) throw Error("category_required");
      const raw = [
        ["category", 30, equal(lost.category, found.category, vocabulary.categories)],
        ["description", 30, description(lost.description, found.description)],
        ["color", 10, equal(lost.color, found.color, vocabulary.colors)],
        ["locality", 15, equal(lost.locality, found.locality, vocabulary.locations)],
        ["date", 15, dateSimilarity(lost.date, found.date)]
      ];
      const features = raw.map(([name, weight, similarity]) => ({
        name, weight, similarity, points: similarity === null ? 0 : weight * similarity
      }));
      const eligible = features[0].similarity === 1;
      return {
        eligible,
        reason: eligible ? null : "category_mismatch",
        score: eligible ? Math.round(features.reduce((sum, f) => sum + f.points, 0) * 1e6) / 1e6 : 0,
        coverage: features.reduce((sum, f) => sum + (f.similarity === null ? 0 : f.weight), 0),
        features
      };
    }
    return {compare};
  }
  const api = {normalize, createMatcher};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.TopilmaMatcher = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
