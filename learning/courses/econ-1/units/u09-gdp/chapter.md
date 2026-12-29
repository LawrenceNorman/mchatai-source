<!-- Made from learning/courses/econ-1/course.json by learning/courses/econ-1/tools/build.py. Do not edit. -->
# Unit 9 · GDP and growth

**After this unit you can:**

- Add up a small economy without counting anything twice
- Compare a country with itself over time, after inflation and for each person
- Compound a growth rate, and estimate how long a doubling takes

**What this unit uses:** real and nominal, from unit 6; growth that compounds (Learning Math, unit 10).

## The problem

"The economy grew 4.3%." What grew? By how much, since when, and did anyone notice?

GDP is the most quoted number in economics and one of the least explained. You can build it yourself from a hundred loaves of bread.

## The example: a hundred loaves, from field to shop

Take one day's bread and follow it back.

- A farmer sells wheat to the mill for $40.
- The mill grinds it, and sells the flour to Ruth for $150.
- Ruth bakes 100 loaves, and sells them for $500.

(To keep it short, flour is her only ingredient, and the farmer buys nothing.)

How much did Perrin Falls make that day? Add the three sales and you get $690. But nobody in town ate $690 worth of anything. There were a hundred loaves, and they sold for $500.

## The idea

**Count each thing once.** The $690 counts the wheat three times: in the wheat, in the flour and in the bread. So count only what each business adds, or only the final sale. Both give the same number. What a business sells, less what it bought to make it, is its **value added**. Add up the value added of every business in a country for a year, and you have **GDP**, which stands for gross domestic product.

![A hundred loaves. The farmer adds $40, the mill $110 and the bakery $350. Together they make $500, the price of the bread. Adding the three sales gives $690, which counts the wheat three times.](figures/09-f1.svg)

**One number, three ways.** Ruth's $350 of value added went somewhere: to Dario, the landlord, the bank and herself. Every dollar spent on a loaf is a dollar of income for someone. So you can count what is made, what is spent or what is earned, and reach the same total. When people say "the economy", they mean this loop.

**Real, and for each person.** GDP rises when prices rise, even if not one more loaf is baked. So the number in the news is real GDP, with inflation taken out, as in unit 6. And a country with more people makes more. To compare lives and not sizes, take out inflation and divide by the number of people.

There's one trap in the US headlines. The quarterly figure is given at an *annual rate*: how much the economy would grow if it did this for four quarters running. A headline of 4.3% means the quarter itself grew by about 1%.

**Growth compounds.** This year's growth builds on last year's. That makes small differences enormous. Here is a rule for your head: divide 70 by the yearly growth in percent, and you have roughly the years it takes to double. At 2%, 35 years. At 7%, ten.

Where does growth come from? More people working, more tools for each of them, and better ways of doing things. The first two run into limits. Unit 5's third baker had no oven. In the long run most of the rise in living standards comes from the third.

**What it leaves out.** GDP counts what is made and sold. It doesn't count how it is shared or what it cost the river. A parent at home isn't in it, and a paid nanny is. Rebuilding after a flood adds to it. It's a measure of activity, and a good one. It was never a measure of how well a country lives, although countries with more of it per person do tend to live longer and bury fewer children.

## Worked example

What did each business add?

```
farmer = $40
mill = $150 − $40 = $110
bakery = $500 − $150 = $350
all three = $40 + $110 + $350 = $500
```

The same as the final sale. Now a real country.

US GDP per person, in dollars of 2015 value, was $56,849 in 2015 and $67,946 in 2025.

```
ten years = $67,946 ÷ $56,849 − 1 = 19.5%
```

What is that a year? Not 1.95%, because growth compounds. Try 1.8%:

```
ten years at 1.8% = (1 + 1.8%)^10 − 1 = 19.5%
```

So 1.8% a year. How long would that take to double?

```
years to double = 70 ÷ 1.8 = 39
```

India started far lower and grew faster. It went from $1,584 to $2,540.

```
ten years = $2,540 ÷ $1,584 − 1 = 60%
ten years at 4.8% = (1 + 4.8%)^10 − 1 = 60%
years to double = 70 ÷ 4.8 = 15
```

Three points of difference a year. One country doubles in a working life. The other doubles about every fifteen years, and is still much poorer today.

## Your turn

**With some help.** A forester sells logs for $200 to a sawmill. The sawmill sells planks for $500 to a carpenter. The carpenter sells tables for $1,400.

- Forester: $200.
- Sawmill: what it sold, less what it bought.
- Carpenter: the same.
- Add the three. Check them against the final sale.

**On your own.**

1. What is the carpenter's value added?
2. A country's GDP rises 6% while prices rise 4%. Roughly how much is real growth? Subtract.
3. In that same country the population grows 1.5%. Roughly how much did real GDP grow for each person?
4. An economy grows 3.5% a year. About how many years until it doubles?

## Say it in your own words

Explain what "the economy grew by 2%" means to someone who says, "I didn't notice."

Three to five sentences, said to someone or written down. The points a good answer has are at the end of the chapter.

## Today

On December 23, 2026 the Bureau of Economic Analysis said that real GDP grew at an annual rate of 4.3% in the third quarter. Turn it into what happened in those three months.

```
one quarter at 1.06% = (1 + 1.06%)^4 − 1 = 4.3%
```

So the quarter grew by about 1.06%. That's a strong quarter. It isn't a year.

These figures are revised, sometimes for years, as slower reports come in. The first estimate of a quarter is a careful guess. When two parties argue over a change of 0.1, they're arguing about less than the guess can see.

## Where this comes from

- **[GDP (Third Estimate), 3rd Quarter 2026](https://www.bea.gov/data/gdp/gross-domestic-product)** (US Bureau of Economic Analysis, December 23, 2026). What GDP is. “GDP measures the value of the final goods and services produced in the United States (without double counting the intermediate goods and services used up to produce them).”
- **[GDP (Third Estimate), 3rd Quarter 2026](https://www.bea.gov/data/gdp/gross-domestic-product)** (US Bureau of Economic Analysis, December 23, 2026). The third quarter of 2026. “Real gross domestic product (GDP) increased at an annual rate of 4.3 percent in the third quarter of 2026”
- **[What to Know: GDP](https://www.bea.gov/resources/learning-center/what-to-know-gdp)** (US Bureau of Economic Analysis, read December 2026). Why the news uses the real figure. ““Real” or “chained” GDP numbers have been adjusted to remove the effects of inflation over time, so different periods can be compared.”
- **[GDP per person, constant 2015 US dollars](https://data.worldbank.org/indicator/NY.GDP.PCAP.KD)** (World Bank, World Development Indicators, updated December 16, 2026). GDP per person in dollars of 2015 value.

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. A farm sells milk for $300 to a dairy. The dairy sells cheese for $800 to shoppers. How much does this add to GDP?
   - **A.** $300
   - **B.** $500
   - **C.** $800
   - **D.** $1,100
2. Why can GDP be counted from what people earn as well as from what they buy?
   - **A.** People always spend exactly what they earn
   - **B.** Income and sales are the same word
   - **C.** Every sale is income for the people who made the thing
   - **D.** The government adjusts the two numbers until they match
3. Country A's total GDP is twice Country B's, and A has four times as many people. Where is GDP per person higher?
   - **A.** It can't be said from this
   - **B.** The same in both
   - **C.** In B
   - **D.** In A, because its total is larger
4. An economy grows 5% a year. About how long does it take to double?
   - **A.** 5 years
   - **B.** 14 years
   - **C.** 20 years
   - **D.** 35 years
5. A US headline says GDP "grew at an annual rate of 4%" last quarter. What happened in those three months?
   - **A.** The economy grew by 4% since the same quarter last year
   - **B.** The economy grew by about 1%
   - **C.** The economy grew by 4%
   - **D.** The economy grew by 16%
6. Which of these does GDP leave out?
   - **A.** A haircut
   - **B.** The rebuilding of a flooded road
   - **C.** A place at a nursery that parents pay for
   - **D.** A grandfather minding his grandchildren

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* Value added: count each thing once. *Review:* Unit 8: percent or percentage point? *Do:* Do the farmer, the mill and Ruth without looking.

**Day 2.** *New:* What is made, spent and earned: one total. *Review:* Why is $690 wrong? *Do:* Name everyone who gets a slice of a $5 loaf.

**Day 3.** *New:* Real, and for each person. *Review:* What does "real" take out? *Do:* Compare the US and India for ten years, in one sentence each.

**Day 4.** *New:* The rule of 70. *Review:* What does "annual rate" mean? *Do:* How long does 3% take to double? And 1%?

**Day 5.** *New:* What GDP leaves out. *Review:* Where does long-run growth come from? *Do:* List two useful things you did this week that GDP missed.

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 4 of "Your turn". *Do:* Explain "it grew by 2%" to someone who didn't notice.

**Day 7.** *New:* The third quarter, in "Today". *Review:* Check yourself, with the chapter closed. *Do:* Find a growth figure. Is it real? For how long? For each person?

## Next

GDP can grow while your neighbor can't find work. Unit 10 counts the people.

## Answers

**Your turn.**

1. $1,400 − $500 = $900. All three: $200 + $300 + $900 = $1,400.
2. 6% − 4% = 2%.
3. 2% − 1.5% = 0.5%.
4. 70 ÷ 3.5 = 20 years.

**In your own words.** A good answer has these points:

- The value of everything made and sold rose by 2%, counting each thing once.
- The figure should already have inflation taken out.
- If the population also grew, each person's share grew by less.
- It's a total. It doesn't say who got the extra, so it can be true and pass someone by.
- 2% is hard to see in a year. Kept up for 35 years, it doubles.

**Check yourself.**

1. **C.** $300 from the farm and $500 from the dairy make $800, the final sale.
2. **C.** The price of a loaf ends up as wages, rent, interest and profit.
3. **C.** Twice the output shared by four times the people is half as much each.
4. **B.** 70 ÷ 5 = 14.
5. **B.** The annual rate says what four such quarters in a row would add up to.
6. **D.** It isn't sold, so it isn't counted, however much it's worth.
