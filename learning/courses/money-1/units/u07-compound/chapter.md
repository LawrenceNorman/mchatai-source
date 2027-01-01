<!-- Made from learning/courses/money-1/course/ by learning/courses/money-1/tools/build.py. Do not edit. -->
# Unit 7 · How money compounds

**After this unit you can:**

- Grow a sum year by year, and in one step with a growth factor
- Estimate a doubling time with the rule of 72
- Say why time matters more than the size of a deposit, and why every long-run rate is an assumption

**What this unit uses:** powers, as repeated multiplication, from Learning Math; interest, principal and APR, from unit 4; APY, from unit 6.

## The problem

"Interest on interest" sounds like a slogan. It is one line of arithmetic, repeated. Until you have run that line yourself, a sentence like "it doubles in fourteen years" is something you take on trust.

This unit runs the line: for one sum, for a deposit made every month, and for a debt, where the same arithmetic works against you.

## The interest earned interest

It is July. The cushion has been in its new account for two months. Rosa notices something small on the statement. In the first month the account paid $7.29. In the second it paid a little more, and part of the reason was that the $7.29 was now earning too.

```
the first month = $2,500 × 3.50% ÷ 12 ≈ $7.29
```

She wants to see what that does over a long time. They take a round sum, $1,000, and a round rate, 5% a year. The 5% is an assumption that shows the shape. No account promises it.

## The idea

**Simple, then compound.** Put $1,000 away at 5%. The first year pays $50. If you take the $50 out every year, every year pays $50. That is simple interest.

Leave the $50 in, and the second year pays 5% of $1,050. **Compound interest** is interest earned on the principal and on the interest already earned.

**One multiplication.** Growing by 5% is the same as multiplying by 1.05. Each further year is one more multiplication. So after a number of years, the sum has been multiplied by 1.05 that many times. That multiplier is the **growth factor**.

| Years | At 3% | At 5% | At 7% |
|---|---|---|---|
| 10 | 1.34 | 1.63 | 1.97 |
| 20 | 1.81 | 2.65 | 3.87 |
| 30 | 2.43 | 4.32 | 7.61 |

**Time does the work.** Read down any column. The factor does not rise by the same amount each decade. It rises by more each time, because each decade starts from a bigger sum.

![One thousand dollars at 5% a year for forty years. With the interest taken out each year, simple interest, it earns a steady $50 and reaches $3,000 in all. With the interest left in, compound interest, it passes $7,000.](figures/07-f1.svg)

**The rule of 72.** For a quick estimate, divide 72 by the yearly rate. The answer is roughly the number of years a sum takes to double.

**A deposit every month.** Most people do not have a lump sum. They have a little each month. Every deposit starts its own compounding on the day it arrives, and the early ones run the longest.

**It runs both ways.** A debt compounds against you by the same line. That is unit 4, seen from here.

## Worked example

**Three years by hand.**

```
after year 1 = $1,000 × 1.05 = $1,050.00
after year 2 = $1,050.00 × 1.05 = $1,102.50
after year 3 = $1,102.50 × 1.05 ≈ $1,157.63
interest in year 3 = $1,157.63 − $1,102.50 = $55.13
```

The third year paid $55.13, where simple interest would still pay $50.

**Decades in one step.**

```
after 10 years = $1,000 × 1.05^10 ≈ $1,628.89
after 20 years = $1,000 × 1.05^20 ≈ $2,653.30
after 30 years = $1,000 × 1.05^30 ≈ $4,321.94
gained in the first 20 years = $2,653.30 − $1,000 = $1,653.30
gained in the last 10 years = $4,321.94 − $2,653.30 = $1,668.64
```

The last ten years add more than the first twenty.

**The rule of 72, checked.**

```
years to double at 6% = 72 ÷ 6 = 12
twelve years at 6% = 1.06^12 ≈ 2.01
```

**$200 every month.** Suppose $200 goes in at the end of each month, at 5% a year, with interest added monthly. There is no short line for this, so I ran it: $31,056.46 after 10 years, $82,206.73 after 20, and $166,451.73 after 30.

```
paid in over 30 years = 30 × 12 × $200 = $72,000
interest over 30 years = $166,451.73 − $72,000 = $94,451.73
```

More than half of the final sum is interest.

**Starting ten years later.** That is the 20-year figure.

```
given up by waiting = $166,451.73 − $82,206.73 = $84,245.00
deposits not made = 10 × 12 × $200 = $24,000
```

Ten years of waiting skips $24,000 of deposits and gives up $84,245.

**The card, the other way.** At an APR of 24%, a balance grows by 2% a month if nothing is paid.

```
a year of 2% a month = 1.02^12 ≈ 1.268
```

So an untouched balance grows by 26.8% in a year, and not by 24%.

## Your turn

1. Grow $2,000 at 4% for two years, one year at a time.
2. Use the table to grow $5,000 at 5% for 20 years.
3. By the rule of 72, about how long does a sum take to double at 4%? At 9%?
4. Two savers each put in $36,000 in all, at 5% a year. One saves $100 a month for 30 years and ends with $83,225.86. The other saves $300 a month for 10 years and ends with $46,584.68. Why is the first so far ahead?

## Your own sum, nine ways

Take one sum of your own. If you have none yet, take one year of the transfer you set up in unit 3. Using the table of growth factors, grow it on paper for 10, 20 and 30 years at 3%, 5% and 7%, and write the nine answers in a grid.

When you have done it, run the short list at the end of the chapter.

## A habit to keep

**Raise your payday transfer by a few dollars**, once a month. Five dollars is plenty. In a month when it cannot rise, it stays where it is.

You mark it yourself when you do it. Only the days you did it are kept; nothing counts the others.

## What the evidence says

- **Settled.** Compound interest is interest earned on interest; that is arithmetic, and the Securities and Exchange Commission teaches it the same way. Source: [US Securities and Exchange Commission](https://www.investor.gov/additional-resources/information/youth/teachers-classroom-resources/what-compound-interest).
- **Settled.** The rule of 72 gives an approximate doubling time, not an exact one. Source: [US Securities and Exchange Commission](https://www.investor.gov/additional-resources/information/youth/teachers-classroom-resources/what-compound-interest).
- **Not shown.** A return that held in the past can be counted on for the decades ahead. Source: [US Securities and Exchange Commission](https://www.investor.gov/introduction-investing/investing-basics/investment-products/mutual-funds-and-exchange-traded-1).

## Today

Every savings statement shows this unit in small. The interest line is a little larger each month even when you add nothing, because last month's interest is now part of the balance.

The Securities and Exchange Commission keeps a free compound interest calculator on its Investor.gov site. It asks for a starting sum, a monthly amount, a number of years and an estimated rate. Notice the word "estimated". The same site warns that past performance does not predict future returns. The arithmetic is certain. The rate you feed it never is.

## Where this comes from

- **[What is compound interest?](https://www.investor.gov/additional-resources/information/youth/teachers-classroom-resources/what-compound-interest)** (US Securities and Exchange Commission, read 2026). Compound interest and the rule of 72, written for a classroom. “Compound interest is the interest you earn on interest.”
- **[Saving and Investing: A Roadmap to Your Financial Security](https://www.sec.gov/investor/pubs/sec-guide-to-savings-and-investing.pdf)** (US Securities and Exchange Commission, read 2026). The same idea in the guide for new savers. “With compound interest, you earn interest on the money you save and on the interest that money earns.”
- **[Compound Interest Calculator](https://www.investor.gov/financial-tools-calculators/calculators/compound-interest-calculator)** (US Securities and Exchange Commission, read 2026). A free calculator for a starting sum and a monthly deposit. “Your estimated annual interest rate.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. $3,000 grows at 5% a year for two years, with the interest left in. What is it worth at the end?
   - **A.** $3,150.00
   - **B.** $3,300.00
   - **C.** $3,307.50
   - **D.** $3,450.00
2. Two accounts each hold $1,000 and pay 5% a year. From the first, the owner takes the interest out every year. In the second it stays in. After 20 years, how do the two accounts compare?
   - **A.** Nobody can say without knowing which bank holds each account
   - **B.** The first holds more, since money taken out cannot be lost
   - **C.** They hold the same, since both paid 5% a year on $1,000
   - **D.** The second holds far more, since its interest earned interest
3. By the rule of 72, about how long does a sum take to double at 8% a year?
   - **A.** 4 years
   - **B.** 9 years
   - **C.** 12 years
   - **D.** 18 years
4. Two savers each pay in $36,000 at the same rate. One pays $100 a month for 30 years. The other pays $300 a month for the last 10 of those years. Who ends with more?
   - **A.** The 10-year saver, since money paid in recently is worth more
   - **B.** Neither, since the total paid in and the rate are the same for both
   - **C.** The 10-year saver, since larger deposits earn interest faster
   - **D.** The 30-year saver, whose early deposits compounded for decades
5. A saver pays in $72,000 over 30 years and ends with $166,451.73. How much of the final sum is interest?
   - **A.** $48,000.00
   - **B.** $72,000.00
   - **C.** $94,451.73
   - **D.** $238,451.73
6. A card charges an APR of 24%, with interest added each month. Nothing is paid and nothing is bought for a year. By about how much does the balance grow?
   - **A.** Exactly 24%, since that is the rate for a whole year
   - **B.** About 27%, since each month's interest is charged interest too
   - **C.** About 2%, since the yearly rate is divided by twelve
   - **D.** About 12%, since the rate applies to half the year on average

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Simple interest, then compound interest. *Review:* What job does each of your accounts have, from unit 6? *Do:* Multiply $1,000 by 1.05 three times, by hand.

**Day 2.** *New:* The growth factor: one multiplication for each year. *Review:* Simple or compound: the interest is taken out each year? *Do:* Pick one sum of your own and write where it sits now.

**Day 3.** *New:* Time does the work: read down a column of the table. *Review:* $3,000 at 5% for two years, interest left in? *Do:* Grow your sum for 10, 20 and 30 years at 5%.

**Day 4.** *New:* The rule of 72. *Review:* Why does the last decade add the most? *Do:* Grow the same sum at 3% and at 7%.

**Day 5.** *New:* A deposit every month, and what waiting gives up. *Review:* About how long does a sum take to double at 8%? *Do:* Check one of your nine answers with the rule of 72.

**Day 6.** *New:* The same line on a debt. *Review:* Problems 1 to 4 of Your turn. *Do:* Write beside your grid that the rates are assumptions.

**Day 7.** *New:* Nothing new today. *Review:* Check yourself, with the chapter closed. *Do:* Look at your payday transfer. Can it rise by a few dollars this month?

## Next

A sum that grows at 5% is not 5% richer each year if prices rise too. Unit 8 puts rising prices into the same arithmetic.

## Answers

**Your turn.**

1. $2,000 × 1.04 = $2,080, and $2,080 × 1.04 = $2,163.20.
2. The factor for 20 years at 5% is 2.65, so $5,000 × 2.65 = $13,250.
3. 72 ÷ 4 = 18 years, and 72 ÷ 9 = 8 years.
4. Time. The first saver's early deposits compound for up to 30 years. None of the second saver's compound for more than 10. The deposits are equal, and the years are not.

**Your own sum, nine ways.** Done right, you can say yes to each of these:

- The sum and where it sits now are written at the top
- The grid has nine numbers: three rates by three spans
- You can say which changed your answers more, the rate or the years
- You checked one answer with the rule of 72
- Beside the grid it says that the rates are assumptions

**Check yourself.**

1. **C.** $3,000 × 1.05 = $3,150, and $3,150 × 1.05 = $3,307.50. The extra $7.50 over $3,300 is interest on the first year's interest.
2. **D.** The first account still holds $1,000 and has paid out $50 a year. The second has compounded to about $2,653.
3. **B.** 72 ÷ 8 = 9 years.
4. **D.** Equal deposits do not mean equal results. What differs is how long each dollar had to grow.
5. **C.** $166,451.73 − $72,000 = $94,451.73. More than half of the final sum is interest.
6. **B.** 24% a year is 2% a month, and twelve months of 2% compound to about 26.8%.
