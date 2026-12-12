# Part 1 — Read the evidence

**Assumptions.** All times are GMT+7. I treat a speed above 900 km/h (a plane) as impossible. The data has no IP location, so I only compare IPs with each other. The Customers table gives only a home city, not an address, so "home" in this report means that city. Confidence is my own judgement: **High** means one strong piece of evidence with nothing against it, or several that agree; **Medium** means the main evidence is missing or something looks odd; **Low** means the evidence points both ways.

## 1. Verdicts

My main rule: a thief usually uses a device the customer does not normally use. So I first compare `device_id` with the customer's usual device. Then I check the place from `latitude`/`longitude` (pasted into a map, 10.77, 106.70 is Ho Chi Minh City) and the time between transactions in `time_gmt7`: distance divided by time gives a speed, to see if the customer could really be there. Last I look at `amount_vnd`. Result: 8 legit, 12 fraud, 1 can't tell.

**Thao**
- **#1 legit (High).** `device_id` is her usual device, and the location is in Ho Chi Minh City, her home city.
- **#2 fraud (High).** `device_id` is new (not her usual one). The same device also appears on Lan's account (#17 to #20), where it is not Lan's device either.
- **#3 fraud (High).** `device_id` is new (it is used again in #10), and the location is Washington, over 14,000 km from Ho Chi Minh City.
- **#4 fraud (High).** `device_id` is new and appears nowhere else. The location is far from Ho Chi Minh City.
- **#5 fraud (High).** `device_id` is new. The `ip_address` is in the same block as #2 and #10.
- **#6 fraud (High).** `latitude`/`longitude` is in the middle of the ocean, so either the GPS was faked or the data is wrong. The `device_id` is also new.
- **#7 fraud (Medium).** `device_id` is new, and `amount_vnd` is 3.5M, more than any earlier purchase. The latitude is invalid, so I do not know where it happened, and I am less sure.
- **#8 fraud (High).** `device_id` is the same as Lan's. At 20:42 it sits between Lan's purchases at 20:36 and 20:50 on that device.
- **#9 can't tell (Low).** The coordinates are in Ho Chi Minh City, only 88 m from #1, which used her usual device. That fits a genuine purchase. But the device is new and the IP is invalid. A location alone is not proof, because #6 shows this data can contain a false location.
- **#10 fraud (High).** `device_id` is the same as #3.

**Minh**
- **#11 and #14 legit (High).** Usual `device_id`, and the location is in Ho Chi Minh City, his home city.
- **#12 and #13 legit (High).** The main evidence is `device_id`: both were made on his usual device, which a thief would not have. Nothing else contradicts it:
  - #12 is in Singapore, about 12 hours after #11 in Ho Chi Minh City (1,089 km). A flight takes a few hours, so he could have made the trip, and his profile says he travels abroad for work.
  - #13 is in Tokyo 10 hours after #12, which is also possible by plane.
  - The `ip_address` is identical in #12 and #13 while the GPS moves between countries. That is what a VPN would do, and his profile says he uses one. It does not prove it, but it matches his story.
- **#15 legit (Medium).** `device_id` is his usual device, the GPS is in Ho Chi Minh City, and the charge is small (260,000 VND). The `ip_address` is new compared with his other transactions, which a VPN could explain. What I cannot explain is that the same IP appears in Thao's #4. Because of that unexplained match I say Medium, not High (see section 2).

**Lan**
- **#16 and #21 legit (High).** Usual `device_id`, and the location is Hanoi.
- **#17 to #19 fraud (High).** `amount_vnd` and `time_gmt7`: three tiny charges (10k, 10k, 20k) in 5 minutes. This pattern fits someone testing whether a stolen card works. The `device_id` is not her usual device.
- **#20 fraud (High).** `device_id` is the same one as #17 to #19, and it is not her usual device. The amount is 4.8M, about 56 times her earlier purchase (85k). And 11.4 hours later she is in Hanoi on her usual device (#21), so she could not have been in Washington.

**Data errors.** Two values are wrong, so I do not treat them as fraud signals.
- **#7:** the latitude is -92.25, but a latitude can only go from -90 to 90. So I do not know where #7 happened, and I give it Medium instead of High.
- **#9:** the IP 156.33.341.9 has a number above 255, which cannot exist in an IP. If it is a typo of 156.33.241.9, it would be in the same IP group as other rows I rate as fraud (#2, #5, #10), and it would lean toward fraud. If it is just a wrong value, it tells me nothing. I cannot know which, so #9 stays "can't tell".

One more value looks odd but is not an error: #6 has a valid coordinate in the middle of the ocean.

**Speed flags.** The script flags #3, #9 and #21 as impossible. Take Lan as an example: #20 is in Washington at 20:50, and #21 is in Hanoi 11.4 hours later. That is 13,345 km, which would need 1,169 km/h, so the two rows cannot both be Lan. The script puts the flag on the later row (#21), but the fake one is #20, because #21 uses her usual device. The same happens with #3 (the fake one is #2) and #9 (the fake one is #8). So a speed flag only tells me that two rows conflict, and I use other fields to decide which one is fake. This also means #9 may be Thao herself.

From this data I also cannot tell whether the thief took over the account or only stole the card number, because there are no login records.

## 2. Connections

**Strong**
- The same device `A8:20:66:58:8D:41` is used on Thao (#2, #8) and Lan (#17 to #20). The SQL query shows it is the only device shared by two customers. They live in different cities and nothing says they know each other, so most likely one person is behind both cases.
- The timing: Thao's #8 (20:42) is between Lan's #19 (20:36) and #20 (20:50), same device, same place. One person was using two stolen cards in the same session.

**Medium**
- Eight transactions have an `ip_address` starting with 156.33.241 or 156.33.242: Thao's #2, #5, #8, #10 and Lan's #17, #18, #19, #20. I rate all eight as fraud, so one IP range links the two customers. But the data does not say who owns these IPs, so this is Medium and not Strong.
- Seven Washington transactions of the two customers are within 170 m of each other. Two different people would not normally buy from almost the same spot, so I think one person set this location.

**Weak**
- Thao's #4 and Minh's #15 share the IP 173.166.164.121. It could be a shared network or VPN. Minh's #15 also uses his usual device and a Ho Chi Minh City location, so the IP alone does not connect him to the others.

So Thao and Lan were very likely hit by the same attacker. Minh is not convincingly connected.

**Was the freeze on Minh's card right?** The alert was fair, but freezing the card was too much. His #15 is a small Netflix charge on his usual device, in Ho Chi Minh City. Only the IP is odd, and that is weak evidence. It would have been better to hold that one transaction and ask him to confirm. I would also ask who owns that IP, because someone else may be using the same network or VPN as him.
