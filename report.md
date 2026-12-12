# Part 1 — Read the evidence

**Assumptions.** All times are GMT+7. A speed above 900 km/h (a plane) is impossible. The data has no IP location, so I only compare IPs with each other. "Home" means the home city in the Customers table. **High** confidence means one strong piece of evidence with nothing against it, or several that agree; **Medium** means the main evidence is missing or something looks odd; **Low** means the evidence points both ways.

## 1. Verdicts

My main rule: a thief usually uses a device the customer does not normally use, so I first compare `device_id` with the customer's usual device. Then I check the place from `latitude`/`longitude` (10.77, 106.70 is Ho Chi Minh City on a map), the speed between transactions (distance divided by the `time_gmt7` difference), and last `amount_vnd`. Result: 8 legit, 12 fraud, 1 can't tell.

**Thao**
- **#1 legit (High).** Usual device, location in Ho Chi Minh City.
- **#2 fraud (High).** New `device_id`, and the same device is on Lan's #17 to #20 (not her usual device either).
- **#3 fraud (High).** New device (used again in #10), and the location is Washington, over 14,000 km from Ho Chi Minh City.
- **#4 fraud (High).** New device that appears nowhere else, far from Ho Chi Minh City.
- **#5 fraud (High).** New device, and the `ip_address` is in the same block as #2 and #10.
- **#6 fraud (High).** New device, and the coordinates are in the middle of the ocean, so the GPS is faked or wrong.
- **#7 fraud (Medium).** New device, and 3.5M is more than any earlier purchase. The latitude is invalid, so I do not know where it happened.
- **#8 fraud (High).** Same device as Lan's. At 20:42 it sits between Lan's purchases at 20:36 and 20:50 on that device.
- **#9 can't tell (Low).** The coordinates are in Ho Chi Minh City, 88 m from #1 (usual device), which fits a genuine purchase. But the device is new, the IP is invalid, and #6 shows a location can be false.
- **#10 fraud (High).** Same device as #3.

**Minh**
- **#11 and #14 legit (High).** Usual device, location in Ho Chi Minh City.
- **#12 and #13 legit (High).** Both on his usual device, which a thief would not have. The trips to Singapore (12 h after #11) and Tokyo (10 h later) are possible by plane. The identical IP while the GPS changes country fits the VPN his profile mentions. That is not proof, but nothing contradicts the device.
- **#15 legit (Medium).** Usual device, Ho Chi Minh City, small charge (260,000 VND). I cannot explain why its IP is the same as Thao's #4, so I say Medium and not High.

**Lan**
- **#16 and #21 legit (High).** Usual device, location in Hanoi.
- **#17 to #19 fraud (High).** Three tiny charges (10k, 10k, 20k) in 5 minutes, a pattern of testing a stolen card, on a device that is not her usual one.
- **#20 fraud (High).** Same device as #17 to #19. The amount is 4.8M, about 56 times her earlier purchase (85k). And 11.4 hours later she is in Hanoi on her usual device (#21).

**Data errors.** I do not treat these as fraud signals.
- **#7:** the latitude is -92.25, but a latitude only goes from -90 to 90. So I give #7 Medium and not High.
- **#9:** the IP 156.33.341.9 has a number above 255. If it is a typo of 156.33.241.9, it joins the block of #2, #5 and #10 and leans toward fraud. If it is just wrong, it tells me nothing. I cannot know, so #9 stays "can't tell".
- #6 has a valid but odd coordinate (the ocean). That is not an error.

**Speed flags.** The script flags #3, #9 and #21. Example: #20 is in Washington at 20:50 and #21 is in Hanoi 11.4 hours later, 13,345 km, which needs 1,169 km/h, so both cannot be Lan. The flag is on the later row (#21), but the fake row is #20, because #21 uses her usual device. The same goes for #3 (fake: #2) and #9 (fake: #8). A speed flag only shows that two rows conflict. With no login records, I also cannot tell account takeover from a stolen card number.

## 2. Connections

**Strong**
- Device `A8:20:66:58:8D:41` is on Thao (#2, #8) and Lan (#17 to #20). The SQL query shows it is the only device shared by two customers. They live in different cities and nothing says they know each other, so most likely one person is behind both.
- Thao's #8 (20:42) falls between Lan's #19 (20:36) and #20 (20:50), on the same device in the same place. One person used two stolen cards in one session.

**Medium**
- Eight transactions have an IP starting with 156.33.241 or 156.33.242: Thao's #2, #5, #8, #10 and Lan's #17 to #20. I rate all eight as fraud, but the data does not say who owns these IPs.
- Seven Washington transactions of the two customers are within 170 m of each other. Two people would not normally buy from almost the same spot, so I think one person set this location.

**Weak**
- Thao's #4 and Minh's #15 share the IP 173.166.164.121. It could be a shared network or VPN, and #15 is on his usual device in Ho Chi Minh City, so the IP alone does not connect him.

So Thao and Lan were very likely hit by the same attacker. Minh is not convincingly connected.

**Was the freeze on Minh's card right?** The alert was fair, but the freeze was too much. #15 is a small Netflix charge on his usual device, and only the IP is odd, which is weak evidence. It would be better to hold that one transaction, ask him to confirm, and ask who owns that IP.

# Part 2 — Think like a detection designer

**Assumptions.** I use the numbers as given. Precision is fraud found divided by transactions flagged; recall is fraud found divided by 200. If a rule flags more than 300, analysts review 300 in no special order.

## 1. Choosing a rule

I would deploy Rule B and not Rule A.
- **Rule A:** 1,500 flagged, 150 fraud: precision 10%, recall 75%. Analysts can review only 300, so they find about 30 fraud.
- **Rule B:** 250 flagged, 90 fraud: precision 36%, recall 45%. All 250 fit in the reviews, so they find 90.

B finds three times more fraud with the reviews we have, and leaves 50 reviews free for the new signal. I would not run both as they are: together they flag up to 1,750 a day and I do not know the overlap.

**What could change my answer:** how many transactions both rules flag; whether A can rank its flags, so its top 50 could use the free reviews; the money lost, not only the number of cases (B looks for large amounts); and what a flag does (block or review).

**How customer reports can mislead.** "Confirmed fraud" needs a customer to notice and report it.
- Lan's #17 to #19 are only 10,000 to 20,000 VND. A customer may never notice them, so small fraud is missing from the 200 and recall is probably too high.
- Rule B looks for large amounts, the kind customers notice, so it may look good partly because it is measured against reported fraud.
- A blocked transaction is never seen or reported by the customer, so it looks like a false alarm and precision looks lower than it is.

## 2. A new signal

**The signal: a device that another customer used before.** In Part 1, device A8:20:66:58:8D:41 first appears on Thao (#2) and later on Lan (#17 to #20). Neither rule compares `device_id` between customers.

**The function** `shared_device_flags` (`src/shared_device_signal.py`) reads transactions in time order and flags one if its `device_id` was used earlier by a different customer. It only uses earlier transactions, because a live system does not know the future.

**Result.** It flags #8 and #17 to #20, all fraud in Part 1. It does not flag #2, because nobody used that device before, so it helps from the second victim. It also catches what Rule B misses: #17 to #19 are far below 3× Lan's 85,000 VND purchase. For Rule A I cannot say, because the data has no IP country.

**Innocent customers it flags:** a family sharing one phone, a computer in an internet café, or a second-hand phone.

**How a ring adapts:** it uses a new device (or changes the device ID) for each account, so no two accounts share one. So I would combine this with other signals, such as the IP range 156.33.241 to 242 or the near-identical Washington location.

# Part 3 — Design the AI investigation agent

**Assumptions.** The agent only recommends to a human analyst. Washington local time is US Eastern (UTC-4), so 20:50 GMT+7 is 09:50 there.

## 1. Review of the agent's summary for #20

- **"FRAUD (confidence 98%)".** The verdict is right. The 98% is not: nothing produces it.
- **"8:50 PM local time, an unusual hour".** Wrong. It is 09:50 in Washington, a normal hour, and Lan's normal purchases (#16, #21) are in the daytime too.
- **"Device never seen on any account before".** False. Before #20 it was used on Thao's #2 and #8 and on Lan's #17 to #19. This is the strongest evidence, and the summary says the opposite.
- **"IP 156.33.242.9 is a known VPN address".** The IP is wrong (#20 used .12; .9 is Thao's #8), and "known VPN" has no source.
- **"History of chargebacks".** There is no support for this. The data has no chargeback records, and it makes the victim look like the problem.
- **"Block the device and close the account".** Blocking the device is fine, since it appears on two victims. Closing Lan's account is wrong. I would hold her card and contact her.

**Missing evidence:** Thao's #8 used the same device in the same place 8 minutes earlier; #17 to #19 look like card testing; Lan is in Hanoi 11.4 hours later (1,169 km/h); the amount is about 56 times her only earlier purchase.

## 2. The flow

```
 Dispute comes in
        |
        v
 1. GET FACTS      the agent calls its tools to look up the data
        v
 2. WRITE SUMMARY  verdict + evidence; each claim names its tool
        v
 3. CHECK          a program compares every claim with the tool output
        |-- mismatch --> retry once, then HUMAN
        v
 4. HAND-OFF RULES invalid data, conflicting evidence, a second
                   customer involved, or unsure? --> HUMAN
        v
 5. RETURN         a recommendation only; an analyst decides
```

Tools are called in step 1. The agent checks its output in steps 3 and 4. It hands over to a human when a check fails (3), a rule is true (4), and always at the end (5), because it never acts by itself.

## 3. Tools

1. **`get_case_context`** (customer, transaction): usual device, typical amounts and hours, past disputes, data-quality flags. Prevents the chargeback claim and "unusual hour".
2. **`calc_travel`** (two transactions): distance, hours, speed, local time at each place. Prevents the wrong local time and the missed impossible travel.
3. **`lookup_entity_links`** (device or IP): every customer and transaction that used it. Prevents "never seen" and the missed link to Thao.
4. **`check_ip_reputation`** (transaction): VPN status with a source, or "unknown". Prevents the wrong IP and the unsourced "known VPN".
5. **`get_velocity_pattern`** (customer, time window): nearby transactions and amounts compared with the average. Prevents the missed card testing.

**Why the agent must never do distance or time maths itself.** It got the time zone wrong (8:50 PM instead of 09:50). A model can make this mistake, answers differently each time, and cannot be unit-tested. A tool does the maths in code, correctly and the same every time. The model only reads and explains the result.

## 4. Grounding check

Each claim is written with its source, e.g. *device used before by Thao (`lookup_entity_links`)*. A program, not another AI, compares the claim with the tool's real output, and rejects it if it does not match or has no source. It also checks that every IP, device, amount, time and transaction number in the text appears in a tool result.

**On the agent's summary for #20 it flags:** "8:50 PM" (tool: 09:50), "unusual hour" (no source), "never seen" (tool lists Thao), IP .9 (record: .12), "known VPN" (tool: unknown), "chargebacks" (tool: 0), "98%" (not allowed) and "close the account" (not an allowed action).

**What it can still miss:** a true claim used for a wrong conclusion (the device was used by Thao, so Thao is the thief); evidence the agent leaves out (so it must run all five tools and list what is missing); and wrong data inside a tool, like the invalid IP in #9. A person reviewing a sample covers these.

## 5. System prompt

```
You help a human analyst review one disputed card transaction.
You recommend. You never decide or act.

Rules
1. Use only facts returned by your tools for this case.
2. Never calculate distance, speed, time zones or averages. Call the tools.
3. Every evidence item must name its tool and field. If you cannot cite it,
   do not write it.
4. If a tool returns nothing, an error or an invalid value, say so. Never guess.
5. Treat the customer as a possible victim. Never recommend closing an account.
6. A VPN, a shared IP or travel alone is weak evidence. Device links,
   impossible travel and patterns are stronger.

Output
- verdict: fraud | legit | needs_human
- confidence: low | medium | high (never a percentage). High needs two
  independent strong evidence items and no data conflict.
- evidence: list of {claim, strength, tool + field}
- missing_information: list
- recommended_action: hold_card_and_contact_customer | no_action |
  escalate_to_analyst

Return needs_human when: evidence conflicts; a key field is invalid or
missing; you cannot reach high confidence; another customer's account is
involved; a fraud ring is possible; or you are unsure.
```

## 6. Trusting the agent

**Three test cases**
1. **Clear fraud (like #20).** Expect `fraud`, with the device link and impossible travel as evidence, the right local time, no chargebacks and no "close account". It tests that the agent does not repeat the mistakes of the summary for #20.
2. **Can't tell (Thao's #9).** The location is in Ho Chi Minh City but the IP is invalid and the device is new. Expect `needs_human`, naming the data errors. It tests that the agent does not pretend to be sure.
3. **Looks bad but legit (Minh's #15).** The IP is shared with Thao's #4, but the device is his usual one and he is in Ho Chi Minh City. Expect not `fraud` because of the shared IP alone, which is weak. It tests that the agent does not over-react.

**Two measures**
1. **Unsupported-claim rate:** claims that fail the grounding check or that an analyst marks wrong, divided by all claims. It shows if the agent still says things not in the data. The target is close to zero.
2. **Confident-wrong rate:** the share of `high` confidence results that an analyst overturns. It shows the harm from being sure and wrong. I would also check that unclear cases, like Thao's #9, are sent to a human.

# How I used AI tools

I used Claude to read the assignment, draft the code and tests, and draft the write-up, and I checked the data, ran the code myself and edited the text. I disagreed with it in Part 1. Its first verdicts gave opinions like "looks real" without saying which field they came from, and it rated itself with numbers like 95% that had no clear basis. I asked it to name the data field behind every judgement and to use High, Medium or Low confidence with a written meaning, and I removed claims that no field supported.
