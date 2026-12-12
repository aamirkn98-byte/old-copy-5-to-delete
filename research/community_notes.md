# Community voices: collection notes

Collected 2026-12-10. Dataset: `engine/data/community_voices.csv` (164 rows; columns id, source, url, date, city, category, text).

## Counts by source

| Source | Rows kept | Pool screened | How collected |
|---|---|---|---|
| App Store India reviews of the Urban Company app (Apple's public RSS feed, not UC's site) | 105 | 986 reviews (10 pages "most recent" + 10 pages "most helpful") | curl with a generic user agent, JSON parsed, keyword screen, then hand-picked |
| consumercomplaints.in (Urban Company brand page) | 47 | 1,200 complaints (listing pages 1-60, 2016 to Dec 2026) | curl with a generic user agent, HTML parsed, keyword screen, then hand-picked |
| Trustpilot (urbancompany.com, India reviewers only) | 12 | about 80 reviews (pages 1-4) | WebFetch. Its summariser returns quotes of 120 characters or fewer, so these rows are short excerpts. They were not checked against raw HTML. |
| Voxya | 0 | 5 complaints | Public pages read. Every complaint was about a one-off service failure and none said anything about re-booking. |
| **Total** | **164** | | |

By year: 2026 68, 2025 6, 2024 12, 2023 15, 2022 25, 2021 24, 2020 10, 2019 and earlier 4.
By category: General/multi-service 44, AC 27, InstaHelp/maid 27, Cleaning 17, Salon 16, Appliance repair 12, Painting 6, Electrician 5, Water purifier 3, Plumbing 3, Pest 2, Massage 2.

**City:** blank for 139 rows. The column is filled only when the text names a city. App Store and Trustpilot reviews carry no location. On consumercomplaints.in, a profile location of "Gurgaon" was ignored because it looks like a default (245 of 1,200 complaints showed it). UC's own replies from its Gurgaon office were also removed before city detection.

**Category:** assigned by keyword rules on the text. If three or more service types are mentioned, the row is "General/multi-service". This column is a rough tag only.

**Text:** verbatim. The `[...]` prefix is the review or complaint title. `...` marks where an excerpt of a long post (600 characters max) starts or ends. Complainant names and emails are replaced with `[name]` / `[email]`. Names of service professionals that appear in the text were left in. `o[censored]rban` and `[protected]` are the forum's own masking.

**App Store URLs:** they point to Apple's public review feed (`itunes.apple.com/in/rss/customerreviews/id=1032480595/json`) with `#review-<id>` added. That anchor is the Apple review id and is not a live page anchor. The "most recent" feed only holds the latest ~500 reviews, so older items came from the "most helpful" feed.

## Blocked or unavailable sources

- **Reddit: blocked. No Reddit rows.**
  - `reddit.com/search.json` returned HTTP 403 to the generic research user agent.
  - WebFetch: "unable to fetch from www.reddit.com".
  - A retry with a browser user agent and the third-party Reddit archives (pullpush, arctic-shift) were refused by the session's permission policy as a workaround to Reddit's block, so they were not used.
  - Web search with `site:reddit.com` returned no Reddit threads.
  - The subreddit-level material this brief targets is therefore missing: r/bangalore, r/mumbai, r/IndianHomeOwners and the others. That includes society WhatsApp groups, building maintenance staff, the "forgot the app" theme and maid/didi referrals.
- **Quora:** HTTP 403 for both curl and WebFetch.
- **MouthShut:** HTTP 403 for both curl and WebFetch.
- **Trustpilot:** 403 to curl. WebFetch works but only gives short excerpts (see above).
- **YouTube comments:** not attempted. They load only through JavaScript or a logged-in API, so they can't be read as a public page.
- **complaintboard.in:** connection failed.
- **Google Play reviews:** not attempted. Play is outside the source list and needs scraping.

**Bias warning:** with Reddit and Quora out, the dataset leans heavily toward complaints. Complaint forums and 1-star app reviews over-represent failures and under-represent quiet churn, such as people who simply stopped opening the app or moved to a local person. Read any theme frequencies with that in mind.

## Themes visible in the data (qualitative)

- **Off-platform leakage is started by the professional.** Several reviewers say the technician offered a personal number or asked to be paid directly: CV005, CV066, CV074, CV137, CV138. In some cases the customer took it up.
- **Price compared with local / neighbour / market rate.** CV008, CV055, CV011, CV112, CV141, CV145 and others. UC is used as a price benchmark ("price comparison and background").
- **Trust is split by category.** Reviewers keep using UC for salon, cleaning or basic carpentry and plumbing, but stop using it for appliance/electronics repair (CV116, Trustpilot "stopped using them for electronics repair") and for AC gas work.
- **Long-tenure users leave after quality decline or price rises.** Tenures of 3, 4, 5, 6, 7, 8-9 and 10 years appear. Examples: CV079 (salon prices, "basic" tier removed), CV065 (weekly society cleaning declining), CV064 (InstaHelp breaking trust in a "#1 go-to app").
- **Re-booking the same professional is a major retention lever, and it breaks:**
  - "Book Again" assigns someone else (CV039).
  - The preferred beautician is shown as unavailable.
  - Wanting to book the same pro for a month.
  - The positive cases are the same mechanism working: being able to rebook pros "takes the guesswork away" (CV089).
- **New substitutes for maid and cleaning.** Snabbit and Pronto apps, local maids, "maids from other platforms".
- **Seasonal and occasion triggers:** Diwali deep cleaning, moving house, a tenant moving in, a function at home, AC before summer.
- **Re-engagement and expiry handling feels hostile.** Wallet balance expired with no reminder while marketing messages kept coming (CV082). There are fake notification badges. Prepaid packs and memberships can't be used.

## 10 most telling verbatim quotes

1. "the professional call the customer and says I will do the service you pay me directly and cancel the UC order. This is the 2nd instant in the two services availed that means 100%." (CV005, App Store, 2023)
   https://itunes.apple.com/in/rss/customerreviews/id=1032480595/json#review-9509023125
2. "Urban claps Salon ladies comes to your place only if you call them directly and not via app (or minimum booking) otherwise they'll cancel at the last minute after confirmation" (CV074, App Store, 2022)
   https://itunes.apple.com/in/rss/customerreviews/id=1032480595/json#review-8892044341
3. "the technician explicitly told me to call his personal number instead of booking through the app if I faced any issues." (CV066, App Store, 2026)
   https://itunes.apple.com/in/rss/customerreviews/id=1032480595/json#review-14080981081
4. "It's a go to app if you don't know local vendors and also for salon services." (CV010, App Store, 2026)
   https://itunes.apple.com/in/rss/customerreviews/id=1032480595/json#review-14882146859
5. "the services are too costly compared to local repairs. I'll stay away from the app and prefer local people going forward. This can at best be used for price comparison and background ." (CV055, App Store, 2026)
   https://itunes.apple.com/in/rss/customerreviews/id=1032480595/json#review-14733199369
6. "There was always a premium versus what you had to pay hiring local people — but it was worth it in the past." (CV011, App Store, 2026)
   https://itunes.apple.com/in/rss/customerreviews/id=1032480595/json#review-14878694588
7. "We are big users o[censored]C. However, we will never again use them for anything electronic. Will just use them for basic carpentry, plumbing" (CV116, consumercomplaints.in, 2022)
   https://www.consumercomplaints.in/urban-company-b115885/page/30#c3188060
8. "I have been regularly using UC for salon services for the past 6 years. Their prices have been steadily increasing, and they've removed basic category. The reason I had started using UC was because of their affordable price" (CV079, App Store, 2026)
   https://itunes.apple.com/in/rss/customerreviews/id=1032480595/json#review-14819013371
9. "The ability to rebook pros and prefer them over getting a new person aligned every time takes the guesswork away in terms of quality of service." (CV089, App Store, 2024). The opposite case is CV039: "Users should not rely on this app if they are expecting to get the same professional as before."
   https://itunes.apple.com/in/rss/customerreviews/id=1032480595/json#review-11427263389
10. "they charged Rs. 7,998 for this same work my neighbour call Hitachi guy they did same work for Rs. 2,200" (CV008, App Store, 2020)
    https://itunes.apple.com/in/rss/customerreviews/id=1032480595/json#review-5906155093

Runner-up: "I had over 700 balance in my wallet and there was no intimation that my balance was about to expire... you keep sending marketing messages" (CV082). This is a re-engagement failure.

## Surveys on how Indian households find help (not in the CSV)

- **IHD study of employers of domestic workers in Delhi and Mumbai.** 1,023 employer households, completed 2015.
  - 50.8% find domestic workers through neighbours.
  - 21.4% find them through other domestic workers.
  - 1.5% use registered agencies.
  - Source: https://www.ihdindia.org/research/gender-and-development/persisting-servitude-and-gradual-shifts-towards-recognition-and-dignity-of-labour-a-study-of-employers-of-domestic-workers-in-delhi-and-mumbai/
  - The larger IHD/CDRA survey of 6,010 households in Delhi and Mumbai also describes recruitment as "largely informal and personalised". I did not extract its exact figures.
- **ILO 2023, "Employer practices and perceptions of paid domestic work".** 403 household interviews in Bengaluru and Chennai, with a recruitment chapter. The PDF was downloaded but could not be text-extracted here, so its recruitment figures are still to be pulled.
  - https://www.ilo.org/publications/employer-practices-and-perceptions-paid-domestic-work-recruitment
- **Redseer, via news coverage.** Home services is about ₹5.1-5.2 trillion (FY25). Online penetration is under 1% of transaction value. The online segment is forecast to grow 18-22% a year to ₹8,500-8,800 crore by FY30. The top 8 cities account for 85-90% of online demand.
  - https://ibef.org/news/india-s-online-home-services-market-to-grow-22-to-rs-8-800-crore-us-1-billion-by-fy30-report
  - https://redseer.com/articles/tapping-into-the-everyday-instant-home-services-and-the-next-habit-loop/
- **ProNearMe survey** (company-run, about 1,000 Delhi-NCR homeowners). It mentions apartment WhatsApp-group recommendations as the traditional channel and claims 47% report fraud by service pros. Treat it with caution because it is vendor research and the article returned 403, so the figures were not checked.
- **LocalCircles:** no survey on how households find plumbers or electricians turned up in search.
