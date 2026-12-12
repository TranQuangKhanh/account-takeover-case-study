# Part 2 — Think like a detection designer

**Assumptions.** I use the numbers in the case as they are: 50,000 transactions a day, about 200 confirmed fraud a day, and 300 reviews a day. Precision is fraud found divided by transactions flagged. Recall is fraud found divided by 200. If a rule flags more than 300 transactions, I assume analysts review 300 of them in no special order, so each reviewed one has the rule's precision.

## 1. Choosing a rule

I would deploy Rule B and not Rule A.

- **Rule A:** it flags 1,500 a day and 150 are fraud, so precision is 10% and recall is 75%. But analysts can only review 300. In 300 reviews they find about 30 fraud, which is 15% of the 200.
- **Rule B:** it flags 250 a day and 90 are fraud, so precision is 36% and recall is 45%. All 250 fit inside the 300 reviews, so analysts really find 90 fraud.

So A looks better on recall, but B finds three times more fraud with the reviews we have. B also leaves 50 reviews free. I would use them for the new signal in section 2, and for the highest-risk cases of Rule A if A can give a score.

I would not run both as they are. Together they flag up to 1,750 transactions a day, which is far above 300, and I do not know how many are flagged by both.

**What could change my answer**
- **How many transactions both rules flag.** If A and B catch the same fraud, A adds almost nothing.
- **Whether A can rank its flags.** If the top 50 of A are much better than the other 1,450, A becomes useful for the free reviews.
- **The money lost, not only the number of cases.** B looks for large amounts, so it may protect more value than 45% suggests.
- **What a flag does.** If a flag blocks the card, a wrong flag costs a customer. If it only sends the case to review, the cost is analyst time.

**How customer reports can mislead.** "Confirmed fraud" depends on a customer noticing and reporting the charge. Part 1 shows three problems:
- Lan's first three Steam payments (#17, #18, #19) are only 10,000 to 20,000 VND. A customer may never notice them, so they would not become "confirmed fraud". Small fraud is missing from the 200, so recall is probably too high.
- Rule B looks for amounts above 3× the average, which is the kind customers notice and report. So B may look good partly because it is measured against the fraud that gets reported.
- If a rule blocks a transaction, the customer never sees it and never reports it. It then looks like a false alarm, so precision looks lower than it really is.

## 2. A new signal

**The signal: a device that was used by another customer before.** In Part 1, the device A8:20:66:58:8D:41 first appears on Thao's account (#2), and later on Lan's account (#17 to #20). A normal customer rarely pays from a device that someone else already used. Rule A and Rule B do not compare `device_id` between customers, so they do not see this.

**How the function works.** `shared_device_flags` in `src/shared_device_signal.py` reads the transactions in time order. For each one, it checks if the `device_id` was already used by a different customer in an earlier transaction. If yes, it flags the transaction. It only looks at earlier transactions, because a live system does not know the future.

**Result on this data.** It flags #8, #17, #18, #19 and #20, and I rate all five as fraud in Part 1. It does not flag #2, because nobody had used that device before. So it helps from the second victim, not the first.

It also catches what Rule B misses. Lan's #17, #18 and #19 are only 10,000 to 20,000 VND, far below 3× her 85,000 VND purchase, so Rule B does not flag them. This signal does not look at the amount. For Rule A I cannot say, because the data has no IP country.

**When it flags an innocent customer.** When people really share a device: a family with one phone or tablet, a computer in an internet café, or a second-hand phone that the old owner used.

**How a fraud ring adapts.** It uses a different device, or changes the device ID, for each account. Then no two accounts share a device, and this signal sees nothing. So I would not use it alone. I would add other signals from Part 1, such as the IP range 156.33.241 to 242 or the almost identical Washington location.
