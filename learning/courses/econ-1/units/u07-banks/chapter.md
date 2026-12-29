<!-- Made from learning/courses/econ-1/course.json by learning/courses/econ-1/tools/build.py. Do not edit. -->
# Unit 7 · Money and banks

**After this unit you can:**

- Show on a balance sheet how a loan makes a deposit
- Say what happens to money when a loan is paid back
- Say why a sound bank can still run short of cash, and what deposit insurance does about it

**What this unit uses:** adding and subtracting; inflation, from unit 6.

## The problem

Most people think a bank takes in savings, puts them in a vault, and lends them out again.

If that were the whole story, there'd be a fixed pile of money going round. There isn't. The pile grows on ordinary Tuesdays, when someone signs a loan.

## The example: Perrin Falls Bank lends Ruth an oven

Ruth wants the second oven from unit 5. It costs $24,000. She goes to Perrin Falls Bank and signs a loan.

This is the bank that morning, in thousands of dollars. The left side is what it has. The right side is what it owes, plus its own cushion.

| It has | | It owes | |
|---|---|---|---|
| Loans to people | 800 | Deposits | 900 |
| Reserves | 200 | Its own cushion | 100 |
| **Total** | **1,000** | **Total** | **1,000** |

Two words. A **deposit** is what sits in your account. To you it's money. To the bank it's a debt, because you can ask for it. **Reserves** are the bank's own ready money: cash in the vault, and its account at the central bank.

Where does Ruth's $24,000 come from? Whose savings does the bank hand over?

## The idea

**What money is.** Money is whatever people will take in payment. Notes and coins are money. So is the number in your account, because a card or a transfer spends it just as well. Most money is a number in a bank account, not paper in a wallet.

**A loan makes a deposit.** The answer to the question is: nobody's. When a bank lends, it types a new deposit into the borrower's account. Tamsin across the road has as much in her account as she had at breakfast. Ruth has $24,000 more. There is more money in Perrin Falls than there was an hour ago.

The bank isn't richer. It has a new loan, which Ruth must repay, and a new debt, which is Ruth's deposit. Both sides grew by the same amount. A list like this, what a bank has beside what it owes, is a **balance sheet**.

![Perrin Falls Bank before the loan, after the loan, and after Ruth pays the oven maker. Both sides always match. In thousands of dollars.](figures/07-f1.svg)

And it runs backwards. When a loan is paid off, the deposit that pays it disappears, and that money is gone. A growing town, with more new loans than repayments, has a growing amount of money.

**What holds a bank back.** If banks can type money, why not type more? First, the money leaves. Ruth pays the oven maker, who banks in the city, and Perrin Falls Bank must send real reserves there. Second, loans go bad. A bank's cushion of its own money is what takes the loss when loans go bad. If the loss is bigger than the cushion, the bank is finished, so the law sets a minimum for it. Third, someone has to want the loan. That depends on its price, which is unit 8.

You may have learned that a bank must keep a tenth of deposits in reserve, and lends the rest. In the United States that rule is gone. The Federal Reserve set the requirement to zero in March 2020. The cushion, the outflow and the borrowers do the limiting.

**Sound, and short of cash.** Loans come back over years. Deposits can be asked for today. So a bank can own more than it owes and still not be able to pay everybody today. Being short of cash and being broke are different things. The trouble is that a rumor of either makes people line up, and the line makes it true. That is a **bank run**.

The cure is to make lining up pointless. Deposits are insured, so if the bank fails, a public fund pays you, up to a limit. And the central bank will lend cash to a sound bank against its good loans.

## Worked example

Follow the oven, in thousands. First, the bank lends.

```
loans = 800 + 24 = 824
deposits = 900 + 24 = 924
it has = 824 + 200 = 1,024
it owes, with the cushion = 924 + 100 = 1,024
```

Both sides match. The town has $24,000 more money than before.

Now Ruth pays the oven maker, whose bank is in the city.

```
deposits = 924 − 24 = 900
reserves = 200 − 24 = 176
it has = 824 + 176 = 1,000
```

The new money didn't vanish. It's in the oven maker's account, in another town. But Perrin Falls Bank now has 24 less in ready money, and that is what it watches.

Then a rumor. By noon, customers want 250 in cash.

```
short by = 250 − 176 = 74
```

Is the bank broke?

```
it has more than it owes by = 1,000 − 900 = 100
```

No. It has 100 more than it owes, and it can't find 74 by noon.

What if it were a different trouble, and a tenth of its loans went bad?

```
loss = 824 × 10% = 82.4
cushion left = 100 − 82.4 = 17.6
```

It would live, barely. At 13% it wouldn't.

## Your turn

**With some help.** A new bank has loans of 500, reserves of 100, deposits of 540 and a cushion of 60. It lends a cafe 40.

- Add 40 to loans. Add 40 to deposits.
- Add up each side. Do they match?
- The cafe spends all 40 at a firm that uses another bank. What changes now?

**On your own.**

1. What are the bank's reserves after the cafe has spent the money?
2. What share of its loans can go bad before the cushion of 60 is gone? Use the new total of loans, and round to the nearest percent.
3. Ruth pays back $2,000 of her loan from her account. What happens to the amount of money in town?
4. A bank has 300 in reserves, and owes less than it has. Depositors ask for 350 today. Is it broke, or short of cash?

## Say it in your own words

Explain to Tamsin why Ruth's loan didn't take anything out of her account.

Three to five sentences, said to someone or written down. The points a good answer has are at the end of the chapter.

## Today

How much of the money is paper? In November 2026 a common count of US money, called M2, was $23,623.4 billion. Currency was $2,415.6 billion of that, and a good part of it is held abroad.

```
currency share = 2,415.6 ÷ 23,623.4 = 10%
```

One dollar in ten. The rest is numbers in accounts.

Insurance stops most runs, up to a limit of $250,000 for each depositor and bank, or credit union. In March 2023 Silicon Valley Bank showed what happens above the limit. About 94% of its deposits were uninsured, mostly from companies. It had also lost money on bonds, so the worry wasn't empty. Customers moved their money by phone, and the bank was closed within days. A line on a screen is faster than a line on a pavement.

## Where this comes from

- **[How is money created?](https://www.bankofengland.co.uk/explainers/how-is-money-created)** (Bank of England, read December 2026). Britain's central bank, on where money comes from. “Most of the money in the economy is created, not by printing presses at the central bank, but by banks when they provide loans.”
- **[Reserve Requirements](https://www.federalreserve.gov/monetarypolicy/reservereq.htm)** (Board of Governors of the Federal Reserve System, read December 2026). The old reserve rule is gone. “the Board reduced reserve requirement ratios to zero percent effective March 26, 2020.”
- **[Money Stock Measures, H.6 release](https://www.federalreserve.gov/releases/h6/current/default.htm)** (Board of Governors of the Federal Reserve System, December 22, 2026). US money and currency, November 2026, seasonally adjusted.
- **[Share Insurance Coverage](https://ncua.gov/consumers/share-insurance-coverage)** (National Credit Union Administration, read December 2026). The limit for credit unions. The fund for banks has the same one. “The Share Insurance Fund insures individual accounts at federally insured credit union up to $250,000”
- **[Review of the Federal Reserve's Supervision and Regulation of Silicon Valley Bank](https://www.federalreserve.gov/publications/2023-April-SVB-Evolution-of-Silicon-Valley-Bank.htm)** (Board of Governors of the Federal Reserve System, April 2023). Silicon Valley Bank before its run. “As of year-end 2022, approximately 94 percent of SVBFG's total deposits were uninsured.”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. What is most of the money in a modern economy?
   - **A.** Notes and coins
   - **B.** Balances in bank accounts
   - **C.** Gold held by the government
   - **D.** Checks in the mail
2. A bank lends you $10,000. Whose account goes down on that day?
   - **A.** The bank manager's
   - **B.** Other savers', by $10,000 shared out among them
   - **C.** The government's
   - **D.** No one's: a new $10,000 deposit is created
3. What happens to the amount of money when people pay back bank loans faster than new ones are made?
   - **A.** It stays the same, because money only moves
   - **B.** It shrinks
   - **C.** It turns into cash
   - **D.** It grows, because banks have more to lend
4. A bank has loans of $400 million and a cushion of $32 million. What share of its loans can be lost before the cushion is gone?
   - **A.** 8%
   - **B.** 12.5%
   - **C.** 32%
   - **D.** 80%
5. A bank owns more than it owes, but can't pay all the customers at its door today. What is it?
   - **A.** In no trouble at all
   - **B.** Short of cash, but not broke
   - **C.** Broke
   - **D.** Breaking the law by lending out deposits
6. How does deposit insurance stop a run before it starts?
   - **A.** It makes banks unable to lose money
   - **B.** It makes the bank keep every deposit in the vault
   - **C.** People no longer gain by being first in line
   - **D.** It forbids people to take money out

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* What counts as money. *Review:* Unit 6: real or nominal? *Do:* Guess how much of your own money is paper.

**Day 2.** *New:* A loan makes a deposit. *Review:* Is a CPI of 336 a percent? *Do:* Write the bank's two columns before the loan.

**Day 3.** *New:* Paying back makes money disappear. *Review:* Whose savings paid for Ruth's oven? *Do:* Follow the $24,000 through all three pictures.

**Day 4.** *New:* What holds a bank back. *Review:* A deposit: whose money, whose debt? *Do:* Explain to someone what the cushion is for.

**Day 5.** *New:* Short of cash, or broke. *Review:* What happens to money when loans are repaid? *Do:* Work out the 13% loss: 824 × 13% against 100.

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 4 of "Your turn". *Do:* Explain Ruth's loan as if to Tamsin.

**Day 7.** *New:* Currency's share, and a run by phone, in "Today". *Review:* Check yourself, with the chapter closed. *Do:* Find the insurance sign or line at your own bank.

## Next

A loan has a price, and one committee in Washington can push on it. Unit 8 follows that push all the way to Ruth's oven.

## Answers

**Your turn.**

1. 100 − 40 = 60.
2. 60 ÷ (500 + 40) = 11%.
3. It falls by $2,000. The deposit she pays with disappears, and so does that much of the loan.
4. Short of cash, by 350 − 300 = 50. It owes less than it has, so it isn't broke, if it can get help in time.

**In your own words.** A good answer has these points:

- The bank didn't move Tamsin's money. It typed a new deposit into Ruth's account.
- The bank now has a loan that Ruth must repay, and owes Ruth a deposit of the same size.
- So there is more money than before, and the bank is no richer.
- When Ruth repays, that money disappears again.
- The bank can't do it without end: the money flows out to other banks, and bad loans eat its cushion.

**Check yourself.**

1. **B.** About a tenth of US money is currency. The rest is numbers in accounts.
2. **D.** The bank adds a loan to one side of its books and a deposit to the other.
3. **B.** Repaying a loan removes the deposit that pays it.
4. **A.** 32 ÷ 400 = 8%.
5. **B.** Its loans are good, but they come back over years.
6. **C.** If you'll be paid anyway, there's no reason to hurry.
