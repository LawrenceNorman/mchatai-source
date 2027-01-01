"""Tests of this book's own functions (extra.py), and of the computed numbers its chapters state in prose: each is
recomputed here and must also be found, written the same way, in the unit that states it."""
import json
import pathlib
import sys
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import calc  # noqa: E402
import extra  # noqa: E402

COURSE = TOOLS.parent / "course"
H = calc.helpers()


def money(v):
    return f"${v:,.2f}"


def prose(unit):
    found = sorted(COURSE.glob(f"{unit}-*.md"))
    return found[0].read_text() if found else None


class Extra(unittest.TestCase):
    def test_minimum_path(self):
        months, interest, path = extra.minimum_path(1000, 0.12, share=0.01, floor=20)
        self.assertAlmostEqual(path[0], 1000 + 10 - 20, places=6)          # 1% + interest is exactly the floor here
        self.assertEqual(months, len(path))
        self.assertAlmostEqual(path[-1], 0, places=2)
        self.assertGreater(interest, 0)
        self.assertEqual(extra.minimum_months(100, 0.0, share=0.5, floor=50), 2)

    def test_balance_after(self):
        self.assertAlmostEqual(extra.balance_after(1000, 0.12, 110, 1), 900, places=6)
        self.assertEqual(extra.balance_after(100, 0.12, 500, 3), 0)

    def test_fees(self):
        self.assertAlmostEqual(extra.with_fee(1000, 0.05, 0.01, 2), 1000 * 1.04 ** 2, places=6)
        self.assertAlmostEqual(extra.with_fee(1000, 0.05, 0.0, 1), 1050, places=6)
        self.assertAlmostEqual(extra.fee_share(0.05, 0.0, 30), 0, places=9)
        self.assertAlmostEqual(extra.fee_share(0.06, 0.0095, 30), 1 - extra.with_fee(1, 0.06, 0.0095, 30) / 1.06 ** 30, places=9)


class StatedNumbers(unittest.TestCase):
    """A number a chapter states that no worked line, answer or quiz key recomputes."""

    def stated(self, unit, *texts):
        chapter = prose(unit)
        if chapter is None:
            self.skipTest(f"{unit} is not written yet")
        for text in texts:
            self.assertTrue(text in chapter, f"{unit} does not state {text}")

    def test_u04_card(self):
        self.assertEqual(extra.minimum_months(4200, 0.24), 183)
        self.assertEqual(H["months_to_clear"](4134, 0.24, 350), 14)
        self.stated("u04", "183 payments", money(extra.minimum_interest(4200, 0.24)), "14 payments",
                    money(H["interest_paid"](4134, 0.24, 350)), money(350 - 82.68))

    def test_u05_loan(self):
        self.assertAlmostEqual(extra.balance_after(4134, 0.24, 350, 2), 3594.01, places=2)      # the card in April
        self.assertGreater(extra.balance_after(4134, 0.24, 350, 8), 1800)                       # September
        self.assertLess(extra.balance_after(4134, 0.24, 350, 9), 1800)                          # October
        self.stated("u05", money(H["pmt"](18000, 0.07, 60)), money(H["pmt"](18000, 0.11, 60)), money(H["pmt"](18000, 0.05, 60)))

    def test_u07_compound(self):
        self.stated("u07", *[money(H["saved"](200, 0.05, y)) for y in (10, 20, 30)], money(H["saved"](100, 0.05, 30)),
                    money(H["saved"](300, 0.05, 10)))
        chapter = prose("u07")
        for years in (10, 20, 30):                                  # the table of growth factors
            cells = " | ".join(f"{(1 + rate) ** years:.2f}" for rate in (0.03, 0.05, 0.07))
            self.assertTrue(f"| {years} | {cells} |" in chapter, f"u07 growth factors for {years} years: {cells}")

    def test_u08_inflation(self):
        chapter = prose("u08")
        self.stated("u08", money(1000 / 1.02 ** 20))
        for text in (f"{(1820 - 1750) / 1750:.0%}", f"{1.035 / 1.037 - 1:.1%}".replace("-", "−"),
                     f"{1.0005 / 1.037 - 1:.1%}".replace("-", "−"), f"{1.03 / 1.037 - 1:.1%}".replace("-", "−"),
                     f"{1.02 ** 20:.2f}", f"${166451.73 / 1.025 ** 30:,.0f}"):
            self.assertTrue(text in chapter, f"u08 states {text}")
        unit = (COURSE / "u08-inflation.json").read_text()          # the answers, and the points of the figure
        self.assertTrue(money(H["grow"](100, 0.03, 10)) in unit, "u08 answer 4")
        self.assertTrue(f"about {1.02 ** 10:.2f} over ten years" in unit, "u08 question 4")
        self.assertTrue(f"about {1.05 / 1.03 - 1:.1%}" in unit, "u08 question 2, the exact way")
        for rate in (0.02, 0.04):
            for years in range(0, 31, 5):
                point = f"[{years}, {round(1000 / (1 + rate) ** years)}]"
                self.assertTrue(point in unit, f"u08 figure at {rate:.0%}: {point}")

    def test_u09_fees(self):
        chapter = prose("u09")
        none, high, low = (extra.with_fee(14000, 0.06, fee, 30) for fee in (0, 0.0095, 0.001))
        self.stated("u09", money(none), money(high), money(low), money(round(none, 2) - round(high, 2)),
                    money(round(low, 2) - round(high, 2)), f"{extra.fee_share(0.06, 0.0095, 30):.1%}",
                    money(H["saved"](200, 0.04, 30)), money(H["saved"](200, 0.05, 30)),
                    f"{1 - H['saved'](200, 0.04, 30) / H['saved'](200, 0.05, 30):.1%}",
                    f"${H['grow'](25000, 0.065, 35):,.0f}", f"${H['grow'](25000, 0.055, 35):,.0f}")
        self.assertEqual(f"{extra.fee_share(0.07, 0.01, 35):.0%}", "28%")                    # the Labor Department's example
        self.assertEqual(round(H["grow"](25000, 0.065, 35), -3), 227000)
        self.assertEqual(round(H["grow"](25000, 0.055, 35), -3), 163000)
        self.assertGreater(extra.fee_share(0.06, 0.01, 30), 0.22)                              # "close to a quarter"
        self.assertLess(extra.fee_share(0.06, 0.01, 30), 0.27)
        unit = (COURSE / "u09-fees.json").read_text()
        for text in (money(H["grow"](10000, 0.05, 20)), money(H["grow"](10000, 0.04, 20)),
                     money(round(H["grow"](10000, 0.05, 20), 2) - round(H["grow"](10000, 0.04, 20), 2)),
                     f'[["", {round(none)}]]', f'[["", {round(high)}]]', f'[["", {round(low)}]]',
                     f"${round(none):,}", f"${round(high):,}", f"${round(low):,}"):
            self.assertTrue(text in unit, f"u09 json states {text}")

    def test_u10_insurance(self):
        a, b = 12 * 250, 12 * 130
        self.assertEqual((a, b), (3000, 1560))
        cushion = 3710 + 250
        self.stated("u10", f"saves ${250 - 130} a month", f"${a - b:,}", f"${8000 - cushion:,}", f"${10 * 12 * 20:,}",
                    f"cover plan B's ${8000:,}", "more than four times the cushion")
        self.assertGreater(18000 / cushion, 4)
        self.assertLess(18000 / cushion, 5)
        self.assertGreater(3400 / cushion, 0.85)                                               # "nearly the whole cushion"
        unit = (COURSE / "u10-insurance.json").read_text()
        for text in (f"${a:,} and plan B costs ${b:,}", f"${a + 4000:,} and plan B costs ${b + 8000:,}",
                     f"12 × $310 = ${12 * 310:,}", f"plan C is ${12 * 400:,} and plan D is ${12 * 220:,}, so D costs ${12 * 400 - 12 * 220:,} less",
                     f"plan C is ${12 * 400 + 3000:,} and plan D is ${12 * 220 + 7500:,}", f"12 × $200 = ${12 * 200:,}",
                     "fits inside the cushion four times"):
            self.assertTrue(text in unit, f"u10 json states {text}")
        self.assertEqual(2000 // 500, 4)
        self.assertEqual(2500 - 2000, 500)
        bars = [bar["parts"] for bar in json.loads(unit)["figures"]["f1"]["bars"]]
        self.assertEqual(bars, [[["Premiums", a]], [["Premiums", a], ["Bills", 4000]], [["Premiums", b]], [["Premiums", b], ["Bills", 8000]]])

    def test_u11_tax(self):
        table = [[24800, 0.10], [100800, 0.12], [None, 0.22]]
        pay, wages = 39000 + 48000, 39000 + 48000 - 3000
        fica = round(wages * (0.062 + 0.0145))
        self.assertEqual((pay, wages, fica), (87000, 84000, 6426))
        self.assertEqual(pay - 3000 - fica - 6000 - 3174, 12 * 5700)                           # the stub adds up to unit 1's take-home pay
        tax = H["bracket_tax"](wages - 32200, table)
        self.assertEqual(tax, 5720)
        self.assertEqual(H["bracket_tax"](160000 - 32200, table), 17540)
        self.stated("u11", f"${pay:,}", f"${fica:,}", f"${12 * 5700:,}", f"${6000 - tax:,.0f}", "top $27,000", "which is $250 a month",
                    f"{tax / wages:.1%}", f"{17540 / 160000:.1%}", "about a dollar a week", "7.65%")
        self.assertEqual(127800 - 100800, 27000)
        self.assertEqual(3000 / 12, 250)
        self.assertAlmostEqual(0.062 + 0.0145, 0.0765, places=9)
        self.assertAlmostEqual(1500 * 0.035 / 52, 1.0, delta=0.05)
        unit = json.loads((COURSE / "u11-tax.json").read_text())
        text = json.dumps(unit, ensure_ascii=False)
        for said in (f"${37800 - 24800:,} × 12% = ${(37800 - 24800) * 0.12:,.0f}", f"${H['bracket_tax'](37800, table):,.0f}",
                     f"${44800 - 24800:,} × 12% = ${(44800 - 24800) * 0.12:,.0f}", f"about {4040 / 70000:.1%}"):
            self.assertTrue(said in text, f"u11 json states {said}")
        bars = [[part[1] for part in bar["parts"]] for bar in unit["figures"]["f1"]["bars"]]
        self.assertEqual(bars, [[32200, 24800, wages - 32200 - 24800], [32200, 24800, 100800 - 24800, 160000 - 32200 - 100800]])
        self.assertEqual(wages - 32200 - 24800, 27000)

    def test_u12_long_run(self):
        prices = 1.025 ** 30
        per100 = {rate: H["saved"](100, rate, 30) for rate in (0.03, 0.05, 0.07)}
        rows = [f"| {rate:.0%} a year | ${per100[rate]:,.0f} | ${per100[rate] / prices:,.0f} |" for rate in per100]
        self.stated("u12", *rows, *[money(v) for v in per100.values()], "$211.20 of take-home pay becomes $360",
                    "about $100,000 to $209,000 of today's money", "Ben's $360 is 3.6 times each line")
        ben = {rate: H["saved"](360, rate, 30) for rate in per100}
        chapter = prose("u12")
        for rate, value in ben.items():
            self.assertAlmostEqual(value, 3.6 * per100[rate], places=4)
            self.assertTrue(f"${value:,.0f}" in chapter, f"u12 states ${value:,.0f} at {rate:.0%}")
        self.assertEqual(round(ben[0.03] / prices, -3), 100000)
        self.assertEqual(round(ben[0.07] / prices, -3), 209000)
        self.assertEqual(48000 * 0.06 / 12, 240)
        self.assertEqual(H["months_to_clear"](4134, 0.24, 350), 14)                             # February 2026 to March 2027: free in April
        unit = json.loads((COURSE / "u12-long-run.json").read_text())
        bars = [[part[1] for part in bar["parts"]] for bar in unit["figures"]["f1"]["bars"]]
        self.assertEqual(bars, [[129600, round(ben[rate]) - 129600] for rate in ben])
        self.assertEqual(360 * 12 * 30, 129600)
        text = json.dumps(unit, ensure_ascii=False)
        for said in (f"${round(ben[0.03]):,}", f"${round(ben[0.05]):,}", f"${round(ben[0.07]):,}", "$1,800, which is $600 more",
                     f"2.5 × ${per100[0.03] / prices:,.0f} = ${2.5 * round(per100[0.03] / prices):,.0f}",
                     f"2.5 × ${per100[0.07] / prices:,.0f} is about $145,400", "about $69,000 to $145,000"):
            self.assertTrue(said in text, f"u12 json states {said}")
        self.assertEqual(round(2.5 * round(per100[0.07] / prices), -2), 145400)

    def test_u13_offer(self):
        dealer, union, same = (round(H["pmt"](*loan), 2) for loan in ((19500, 0.095, 84), (17500, 0.072, 60), (17500, 0.095, 60)))
        self.assertEqual((dealer, union, same), (318.71, 348.17, 367.53))
        self.stated("u13", f"84 of {money(dealer)}", f"60 of {money(union)}", f"{money(same)} a month", money(84 * dealer), money(60 * union),
                    money(60 * same), money(84 * dealer - 60 * union), "runs two years longer", f"{2210 / 3670:.1f}", "$1.83")
        self.assertEqual((84 - 60) / 12, 2)
        self.assertEqual(3710 + 2 * 250, 4210)
        self.assertLess(extra.balance_after(4134, 0.24, 350, 11), 900)                         # "a card nearly paid": December 2026
        self.assertAlmostEqual(extra.balance_after(4134, 0.24, 350, 11), 881.06, places=2)
        unit = json.loads((COURSE / "u13-offer.json").read_text())
        bars = [[part[1] for part in bar["parts"]] for bar in unit["figures"]["f1"]["bars"]]
        self.assertEqual(bars, [[17500, 2000, round(84 * dealer - 19500)], [17500, round(60 * union - 17500)]])
        text = json.dumps(unit, ensure_ascii=False)
        for said in (f"${round(84 * dealer):,}", f"${round(60 * union):,}", f"${60 * 389:,}", f"${72 * 339:,}", f"${48 * 295:,}",
                     f"which is ${72 * 21.5 - 1200:,.0f} more", f"so ${27560 - 66 * 410} on the page"):
            self.assertTrue(said in text, f"u13 json states {said}")


if __name__ == "__main__":
    unittest.main()
