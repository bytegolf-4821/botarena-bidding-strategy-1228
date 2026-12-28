// Deterministic BotArena bidding strategy.
//
// How it chooses a bid: capacity (24 units) is far scarcer than demand
// (30 orders averaging ~3 units), so profit per capacity unit matters more
// than win rate. It passes when there is no surplus (ceiling <= 3*size),
// when capacity is insufficient, or when surplus per unit is under 2 points
// (relaxing to 0.5 in the last 4 orders so capacity is not stranded).
// Otherwise it bids near the ceiling (cost + 90% of surplus) while orders
// are plentiful relative to leftover capacity -- losing a contested order
// is fine, uncontested later orders pay more per unit -- and shades down
// toward cost (cost + 20% of surplus) as orders dwindle relative to
// leftover capacity, so capacity is spent rather than stranded.
// Pure function of each input line: no randomness, no network, no clock,
// so two runs write identical bytes. Bids are whole points, always above
// cost and never above the ceiling.
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

function bid(size: number, ceiling: number, capacity: number, ordersLeft: number): number | null {
  const cost = 3 * size;
  const surplus = ceiling - cost;
  if (surplus <= 0 || size > capacity) return null;
  const minSurplusPerUnit = ordersLeft > 4 ? 2.0 : 0.5;
  if (surplus / size < minSurplusPerUnit) return null;
  const ratio = capacity / Math.max(1, 3 * ordersLeft);
  let shade: number;
  if (ratio < 0.35) shade = 0.9;
  else if (ratio > 0.8) shade = 0.2;
  else shade = 0.9 + ((0.2 - 0.9) * (ratio - 0.35)) / 0.45;
  return Math.min(ceiling, cost + Math.max(1, Math.round(surplus * shade)));
}

const inputDir = process.env.MAKEFUN_INPUT_DIR || "/input";
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const inputFile = readdirSync(inputDir).find((f) => f.endsWith(".in")) as string;
const text = readFileSync(join(inputDir, inputFile), "utf8");
const lines = text.split("\n").filter((l) => l.trim() !== "");
const n = parseInt(lines[0], 10);
const answers: string[] = [];
for (let i = 1; i <= n; i++) {
  const [order, size, ceiling, capacity] = lines[i].trim().split(/\s+/).map(Number);
  const ordersLeft = 31 - order;
  const amount = bid(size, ceiling, capacity, ordersLeft);
  answers.push(amount === null ? "pass" : String(amount));
}
mkdirSync(outputDir, { recursive: true });
writeFileSync(join(outputDir, inputFile.replace(/\.in$/, ".out")), answers.join("\n") + "\n");
