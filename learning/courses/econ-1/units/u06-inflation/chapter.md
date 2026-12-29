<!-- Made from learning/courses/econ-1/course.json by learning/courses/econ-1/tools/build.py. Do not edit. -->
# Unit 6 · Inflation

**After this unit you can:**

- Turn a basket of prices into an index, and an index into an inflation rate
- Tell one dear price from inflation
- Turn a pay rise into a real one

**What this unit uses:** percent change (Learning Math, unit 1); supply and demand, from unit 2.

## The problem

Dario got a 3% raise. He's working the same hours, he buys the same things, and there's less left on Friday.

He isn't imagining it. But "everything's gone up" isn't a measurement, and you need one before you can say whether he's ahead or behind.

## The example: Dario's week

Here's what Dario spends in a week, with last year's prices and this year's.

| | Last year | This year |
|---|---|---|
| 8 loaves | $40 | $44 |
| 10 bus rides | $20 | $21 |
| Heating | $40 | $38 |
| **The basket** | **$100** | **$103** |

Bread went up 10%. Heating went down 5%. His week went up 3%.

And his pay went up 3% too. So on these numbers he has stood still. Then why does he feel poorer? We'll come back to him with the whole country's prices.

## The idea

**All prices, not one.** Inflation is a rise in prices in general, not in the price of one thing. Dearer bread by itself is a bread story: unit 2 told it, with flour in the lead. When bread, rent, haircuts and bus rides all go up together, something wider is happening. Each dollar buys less.

**Measure it with a basket.** You can't average a haircut and a house. So a statistics office does what Dario did. It works out what households buy, prices that same basket every month, and watches the total. To make the numbers easy to compare, it sets one period to 100. The result is a **price index**. The best known in the United States is the Consumer Price Index, or CPI.

To get the inflation rate, divide the change in the index by the old index. The index itself is not a percent. A CPI of 336 doesn't mean 336% of anything today. It means the basket costs 3.36 times what it cost when the count began, in the early 1980s.

Your own basket isn't the average one. If you drive a lot, or rent in a town where rents jumped, your inflation is different from the news. That's one honest reason Dario feels poorer. The other is that we notice the prices that rise, and the ones we pay often.

**Take it out.** A number in the dollars of the day is called **nominal**. A number with inflation taken out is called real. For pay, divide what your pay grew by, by what prices grew by. If pay grew 3% and prices grew 5%, your **real wage** fell. Subtracting gives nearly the same answer when the numbers are small.

**Slower isn't lower.** This is the mistake to listen for. When inflation falls, prices are still going up. They are going up more slowly. If it goes from 8% to 3%, nobody gets last year's prices back. For that, inflation would have to be below zero.

![An example basket. Inflation slows from 8% to 5% to 2%, and the price of the basket keeps rising: $100, $108, $113.40, $115.67.](figures/06-f1.svg)

**Where does it come from?** In short: more spending chasing the same goods, or fewer goods for the same spending. Often it's both. When people come to expect it, sellers and workers build it into next year's prices and pay, and it keeps itself going. Units 7 and 8 look at who can slow it down.

## Worked example

Dario's basket first.

```
this year = 8 × $5.50 + 10 × $2.10 + $38 = $103
inflation = ($103 − $100) ÷ $100 = 3%
```

Now the country. In November 2025 the CPI stood at 324.122. A year later it was 336.040.

```
inflation = (336.040 − 324.122) ÷ 324.122 = 3.7%
```

Average hourly pay went from $37.00 to $38.10.

```
pay = ($38.10 − $37.00) ÷ $37.00 = 3.0%
```

Pay up 3.0%, prices up 3.7%. Now take the prices out.

```
real wage = (38.10 ÷ 37.00) ÷ (336.040 ÷ 324.122) − 1 = −0.7%
```

The average American worker got a raise and could buy slightly less with an hour's pay. In dollars, the raise was $1.10. To keep level it had to be more.

```
needed to keep level = $37.00 × 336.040 ÷ 324.122 = $38.36
short by = $38.36 − $38.10 = $0.26
```

Twenty-six cents an hour. That's the size of what Dario feels.

## Your turn

**With some help.** A price index goes from 250 to 260. Your rent goes from $1,000 to $1,030.

- The change in the index: 260 − 250. Divide it by 250.
- The change in your rent: $30. Divide it by $1,000.
- Did your rent rise faster or slower than prices in general?

**On your own.**

1. What was the inflation rate?
2. In real terms, did your rent go up or down?
3. A salary goes from $50,000 to $53,000 while prices rise 4%. Roughly how much did it rise in real terms? Subtract.
4. Inflation goes from 6% to 2%. A coffee cost $4.00 at the start of the 2% year. What would you expect at the end, if it follows the average?

## Say it in your own words

Explain to Dario how he can get a raise and buy less.

Three to five sentences, said to someone or written down. The points a good answer has are at the end of the chapter.

## Today

Use the same tool on the loaf. A pound of white bread cost $1.362 on average in November 2016 and $1.875 in November 2026.

```
bread = ($1.875 − $1.362) ÷ $1.362 = 38%
all prices = (336.040 − 241.353) ÷ 241.353 = 39%
```

Bread went up by more than a third in ten years, and so did everything else. In real terms the loaf stood still. That's worth remembering when a headline says that something "costs more than ever". Nearly everything does, nearly every year. The question is whether it rose faster than the rest.

Film studios use the opposite trick. "The biggest opening of all time" is nominal. Take out inflation and older films move back up the list.

## Where this comes from

- **[What is inflation, and how does the Federal Reserve evaluate changes in the rate of inflation?](https://www.federalreserve.gov/faqs/economy_14419.htm)** (Board of Governors of the Federal Reserve System, read December 2026). One price isn't inflation. “Inflation cannot be measured by an increase in the cost of one product or service, or even several products or services.”
- **[Consumer Price Index, all items](https://data.bls.gov/series-report)** (US Bureau of Labor Statistics, November 2026 figures). The Consumer Price Index, all items, not seasonally adjusted.
- **[Average hourly earnings, all private employees](https://data.bls.gov/series-report)** (US Bureau of Labor Statistics, November 2026 figures). Average hourly earnings.
- **[Average price of white bread](https://data.bls.gov/series-report)** (US Bureau of Labor Statistics, November 2026 figures). White bread, a pound, US city average.
- **[Food Price Outlook: Summary Findings](https://www.ers.usda.gov/data-products/food-price-outlook/summary-findings)** (Economic Research Service, US Department of Agriculture, December 2026). The Department of Agriculture's page gives the same yearly rate. “It was up 3.7 percent from November 2025.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A frost doubles the price of oranges. Other prices don't change. Is this inflation?
   - **A.** No, it is a change in one price
   - **B.** No, because oranges are cheap
   - **C.** Yes, because shoppers pay more in total
   - **D.** Yes, because a price doubled
2. A price index goes from 200 to 210 in a year. What was inflation?
   - **A.** 2.1%
   - **B.** 5%
   - **C.** 10%
   - **D.** 210%
3. The CPI is 336. What does that tell you?
   - **A.** Inflation is 3.36%
   - **B.** The basket costs 3.36 times what it cost in the base period
   - **C.** Prices rose by 336% this year
   - **D.** The basket costs $336
4. Pay rises 5% in a year when prices rise 3%. Subtract to find the rough change in real pay.
   - **A.** 1.7%
   - **B.** 2%
   - **C.** 5%
   - **D.** 8%
5. "Teachers' pay is at a record high." What should you ask first?
   - **A.** Whether other jobs also have records
   - **B.** Whether it is a record after inflation
   - **C.** Whether the record is an exact number
   - **D.** Whether teachers work hard
6. Inflation falls from 8% to 3%. What is happening to prices?
   - **A.** They have stopped changing
   - **B.** They are still rising, more slowly than before
   - **C.** They are back to where they were before the rise
   - **D.** They are falling by 5%

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Inflation: prices in general, not one price. *Review:* Unit 5: the two numbers a wage lies between. *Do:* List the five things you spend most on.

**Day 2.** *New:* The basket and the index. *Review:* Is a frost in the orange groves inflation? *Do:* Work out Dario's basket yourself.

**Day 3.** *New:* Real and nominal. *Review:* From 250 to 260: what rate? *Do:* Take an old price you remember and ask what rose with it.

**Day 4.** *New:* Slower isn't lower. *Review:* What does a CPI of 336 mean? *Do:* Listen for "inflation fell" and say what prices did.

**Day 5.** *New:* Your basket isn't the average basket. *Review:* Pay up 3.0%, prices up 3.7%. What happened? *Do:* Which of your five things rose most this year?

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 4 of "Your turn". *Do:* Explain to someone how a raise can buy less.

**Day 7.** *New:* The loaf over ten years, in "Today". *Review:* Check yourself, with the chapter closed. *Do:* Find a "record high" and ask: real, or nominal?

## Next

We've measured inflation. To see where it starts and who can stop it, you need to know where money comes from. It isn't mostly printed.

## Answers

**Your turn.**

1. (260 − 250) ÷ 250 = 4%.
2. Down. It rose by 3% while prices in general rose by 4%. You pay more dollars, and they are worth less.
3. The raise is $3,000 ÷ $50,000 = 6%. Less 4%, it is about 2%.
4. $4.00 × 1.02 = $4.08. Not back down: up more slowly.

**In your own words.** A good answer has these points:

- The raise is in dollars, and what matters is what the dollars buy.
- Compare the percent rise in pay with the percent rise in prices.
- From November 2025 to November 2026 average pay rose 3.0% and prices 3.7%, so real pay fell about 0.7%.
- His own basket may have risen more or less than the average one.
- If inflation now slows, prices don't come back. He would need pay to grow faster than prices.

**Check yourself.**

1. **A.** Inflation is about prices in general. One price moving is a story about that market.
2. **B.** (210 − 200) ÷ 200 = 5%.
3. **B.** An index compares with a starting period set to 100. The rate comes from comparing two index numbers.
4. **B.** 5% − 3% = 2%, a real raise.
5. **B.** In the dollars of the day nearly everything sets records.
6. **B.** A lower rate means a slower climb, not a way back down.
