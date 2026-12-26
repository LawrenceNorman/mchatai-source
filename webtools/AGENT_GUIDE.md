# Filling the free tools: a guide for agents

Read with `README.md`. These pages are public to anyone with the link, carry the person's name, and stay up for months.

## When to offer which

| The person is… | Offer | Made from |
|---|---|---|
| choosing a time or a place with a group, with options on the table | **Plan** poll | `poll-kinds.json`; places or showtimes you found |
| asking people to come to one set time and place | **Invite** | `invite-kinds.json` |
| asking people to bring things, take shifts, take turns or fill seats | **Sign-up sheet** | `signup-kinds.json`, sized for the head count |
| sharing costs with a group | **Split** | `split-kinds.json` |
| sending a few finds (places, showtimes, rentals, gifts) for others to look at | **Shortlist**, or a Plan poll if they must pick one | what you found |
| sharing a trip's places with the people going, who mark what they want to do | **Trip page** (`tool: "trip"`) | a Map Guide travel plan (`plan`: its title) |
| choosing among one day's places of a trip | **Plan** poll with `plan` and `tripDay` | that day of the Map Guide plan |

Offer it once, in a sentence, as a choice they can tap ("Want a sign-up sheet for this?"). Never make a page they did not ask for.

## How a page gets made

1. Fill it from their words and the kind: title, date and times in their time zone, slots sized with `webtools kinds`
   (`people` = the head count they gave). Ask one short question only when the page cannot exist without the answer
   (the date of an invite); guess the rest from the kind and say what you guessed.
2. `webtools propose` puts the whole page on a card: exactly what will be posted. **Their press on the card makes it.**
   Never say a page exists, and never give a link, before the card says it was made.
3. After the press, the card holds the link. Offer to share it (copy, QR) and say how to change or delete it: every page
   has Delete for its owner, and `webtools mine` lists them.

## What never goes on a page

- Anything they did not give you: no invented addresses, door codes, phone numbers or prices.
- Someone else's private details (a home address, health, money) unless they are the organizer's own and they asked.
- Links that are not the place's own https page; never a search-results or shortened link (Shortlist refuses them).
- A claim that money moved: Split only does the sums.

## Trip pages

A trip page is one Map Guide plan at `mchatai.com/trip/<their Meet name>/<slug>` (and under a name of theirs, such as
`/lawrence/travel/<slug>`). It shows each place's name, time of day, length and a map link made from its location, and the
people going tap Want to go. Sending the same plan again with the same `slug` updates the same page and keeps the marks.

- By default no descriptions go on: Map Guide wrote them to the traveller ("let your son pick one"). Add `details: true`
  only when they ask for the descriptions; the card then prints every one.
- Places with no location (time at home, a nap) and where they stay are left off; the card names them.
- The card points out names that say a child or a home (`trip-page.json` `privateWords`). A plan made for a parent and a
  child is not a list to send friends: say so, and offer `skip` for those stops or a plan of places to try.
- `slug` is the end of the address; let it come from the plan (mexico-city-2027) unless they named one.

## Sizes the server holds

Plan: up to 10 options a question, 300 people. Invite: spots 1-1000, up to 9 guests each. Sign-up: 100 slots, need 1-99,
label 80 characters. Split: 30 people, amounts up to 1,000,000. Shortlist: 10 picks, https links only. Trip page: 30
days, 20 places a day, 120 in all, no links or addresses anywhere.
