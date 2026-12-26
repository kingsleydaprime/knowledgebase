---
id: ded24d5f-0db0-420e-95c3-7a9b8fe5820d
---

# Edge Computing and Multi-Cloud

**Some work must be done near the person or the machine that needs the answer, and some must not depend on one company, so not everything belongs in one big cloud.**

## Before you start
<!-- bite: da30ef60-2dde-4fc1-ae63-7ed31b724f36 -->

- You know regions, zones and egress: [[devops/08-cloud/01-cloud-fundamentals|Cloud Fundamentals]].
- You can work out downtime for one copy and for a pair: [[devops/08-cloud/04-cloud-databases|Cloud Databases]].

**After this lesson you will be able to:**

1. Work out how much waiting comes from distance alone.
2. Say what a CDN, an edge function and a gateway do.
3. Decide with a sum if work belongs at the edge or in the cloud.
4. Weigh hybrid and multi-cloud, with their real price.

## What edge computing is
<!-- bite: 7d9366de-fa54-49ae-b200-e81197f17733 -->

A parent in Lagos taps "Pay". The nearest full region of PayFees' provider is in Cape Town, and its receipts sit in London. The tap crosses an ocean, and the answer comes back over it. You can buy a faster server. You can't buy a shorter ocean.

> **Edge computing is doing the computing and keeping the data close to where the data is made or used, instead of only in a distant data centre.**

**The edge** is not one place. It is anything nearer than the big region: a small data centre in your own city, a box in a factory, the phone in your hand.

## Think of it like this
<!-- bite: 3a23ba25-69d0-4074-bdbd-e088c656597d -->

The big market has everything, but it is far. So your street has a kiosk. The kiosk sells bread, water and airtime, because everybody on the street wants them every day. For a wedding cloth you still go to the market.

Where it stops matching: bread is eaten once, and a kiosk can sell the same file ten thousand times. And when the price changes at the market, every kiosk must hear about it.

## Terms used at the edge
<!-- bite: 04a0063e-dc95-45b3-8a27-73ef91b1b0b3 -->

1. **Origin**: This is the main server, which has the true copy.
2. **CDN (content delivery network)**: This is a company's many small stores of files around the world.
3. **Cache hit**: This is when the near store already has the file. When it hasn't, it is a **miss**.
4. **Round trip**: This is the way there and back. Its time is called **RTT**.
5. **Bandwidth**: This is how much data a line carries in a second.
6. **Gateway**: This is a small computer that gathers data from many devices and passes on what matters.
7. **Data residency**: This is the rule about which country the data must stay in.
8. **Lock-in**: This is when leaving a provider would cost so much that you stay.

## Distance is time
<!-- bite: 5cd83b35-21cc-414c-9457-900c15b59cfb -->

Light in a glass fibre travels about 200,000 km in a second. That is 200 km in one millisecond. Nothing on your network will ever be faster:

$$t = \dfrac{2d}{v}$$

- $t$ is the round-trip time, in milliseconds (ms).
- $d$ is the length of the way, in kilometres (km).
- $v = 200$ km/ms is the speed of light in the fibre.
- The 2 is there because the answer must come back.

## Worked example 1: Lagos to London
<!-- bite: 53fa3056-890f-4f7b-bc57-21cb1eaf7acc -->

**What we know:** $d = 5000$ km in a straight line; $v = 200$ km/ms. **What we want:** $t = ?$

$$\begin{aligned}
t &= \dfrac{2d}{v} &&\text{put the values in} \\
t &= \dfrac{2 \times 5000}{200} &&\text{multiply on top} \\
t &= \dfrac{10000}{200} &&\text{divide} \\
t &= \mathbf{50 \text{ ms}}
\end{aligned}$$

The real time is nearer 100 ms, because the cable goes round the coast and machines on the way need time too. Now, opening a safe page needs about 4 round trips: some for "hello", some for the secret keys, one for the page. That is 400 ms before the first letter appears.

From a store in Lagos, 20 km away, light needs 0.2 ms.

![Two paths from a phone in Lagos. The short one goes to a store in the same city. The long one goes to an origin in London, 5000 km away.](../images/ec-distance.svg)

## A CDN: the kiosk on the street
<!-- bite: 54c0495a-0c6d-4e9f-a233-b540cda43aea -->

The school's logo, the pictures and the price list are the same for everybody. So a CDN keeps copies near the people. On average you wait

$$t_{\text{avg}} = t_e + (1 - h) \times t_o$$

- $t_e$ is the time to the near store, in ms. Everybody pays it.
- $t_o$ is the extra time to the origin, in ms. Only a miss pays it.
- $h$ is the **hit ratio**, the part of requests that the near store can answer.

## Worked example 2: nine in ten
<!-- bite: 10f4b255-b2f4-4007-a348-87f229e53c95 -->

**What we know:** $t_e = 10$ ms, $t_o = 110$ ms, $h = 0.9$. **What we want:** $t_{\text{avg}} = ?$

$$\begin{aligned}
t_{\text{avg}} &= t_e + (1 - h) \times t_o &&\text{put the values in} \\
t_{\text{avg}} &= 10 + (1 - 0.9) \times 110 &&\text{subtract in the bracket} \\
t_{\text{avg}} &= 10 + 0.1 \times 110 &&\text{multiply} \\
t_{\text{avg}} &= 10 + 11 &&\text{add} \\
t_{\text{avg}} &= \mathbf{21 \text{ ms}}
\end{aligned}$$

And the bill? Out of 1,000 GB a month, the origin only sends 100 GB. The CDN does the rest, and usually for less.

![Average waiting time against the hit ratio. It falls in a straight line from 120 milliseconds at no hits to 10 at all hits, and passes 21 at a hit ratio of 0.9.](../images/ec-hit.svg)

**Trap:** never let a CDN keep a page that belongs to one person. "Your balance" from the shared store may be somebody else's balance. Mark such answers `Cache-Control: private, no-store`.

**Your turn.** Somebody puts today's date in the name of every picture, and the hit ratio falls to 0.4. What is the average now?

<details><summary>Check</summary>

**What we know:** $t_e = 10$ ms, $t_o = 110$ ms, $h = 0.4$. **What we want:** $t_{\text{avg}} = ?$

$$\begin{aligned}
t_{\text{avg}} &= t_e + (1 - h) \times t_o &&\text{put the values in} \\
t_{\text{avg}} &= 10 + (1 - 0.4) \times 110 &&\text{subtract in the bracket} \\
t_{\text{avg}} &= 10 + 0.6 \times 110 &&\text{multiply} \\
t_{\text{avg}} &= 10 + 66 &&\text{add} \\
t_{\text{avg}} &= \mathbf{76 \text{ ms}}
\end{aligned}$$

</details>

## The steps between you and the cloud
<!-- bite: 7e95d488-7a7a-4e86-a426-2548f663c598 -->

| Where | How far | Good for | Weak at |
| :-- | :-- | :-- | :-- |
| the device: phone, camera, car | 0 | instant answers, private data, no network | small power |
| a gateway in the building | about 1 ms | joining many sensors, going on when the internet is down | somebody must look after it |
| an edge site in the city | 5 to 20 ms | CDN, edge functions, video | few services, little memory |
| the region | 50 to 150 ms | databases, reports, training models | distance |

An **edge function** is a small piece of code that the CDN company runs in all its stores. It checks a login, chooses a language, or sends you to the nearest server. It is short and forgets everything between two calls, so it doesn't replace the main app.

![A ladder of four places: device, gateway, edge site and region. Going up, the waiting time and the computing power both grow.](../images/ec-ladder.svg)

## Why else? Four good reasons
<!-- bite: 3705cb38-9a88-4d7c-9a88-2205d715bd8f -->

1. **Speed**: a car, a robot or a game can't wait for an ocean.
2. **Less data to send**: a camera makes a flood of pictures, and you want one number.
3. **Going on alone**: the internet goes, and the clinic's fridge must still raise its alarm.
4. **Privacy and law**: the faces stay in the building.

If none of the four is true, use the plain region. A hundred small boxes on a hundred walls are a hundred things to patch, and somebody can also just carry one home.

## Worked example 3: twenty cameras at a toll gate
<!-- bite: b00ac2ab-a113-4573-9023-276d6cf457de -->

Each camera makes 4 Mb/s of video. A small computer at the gate can count the cars and send only the counts, 0.02 Mb/s for each camera.

**What we know:** 20 cameras, 4 Mb/s, 0.02 Mb/s. **What we want:** bandwidth for each way $= ?$

$$\begin{aligned}
\text{video} &= \text{cameras} \times \text{rate} &&\text{put the values in} \\
\text{video} &= 20 \times 4 &&\text{multiply} \\
\text{video} &= \mathbf{80 \text{ Mb/s}}
\end{aligned}$$

$$\begin{aligned}
\text{counts} &= \text{cameras} \times \text{rate} &&\text{put the values in} \\
\text{counts} &= 20 \times 0.02 &&\text{multiply} \\
\text{counts} &= \mathbf{0.4 \text{ Mb/s}}
\end{aligned}$$

That is 200 times less. The first needs a costly line. The second fits on a phone card.

## Near and slow, or far and fast?
<!-- bite: 024eb351-d77c-4f79-88b5-3b98970b5929 -->

The computer at the edge is close but weak. The one in the cloud is strong but far. Which one answers first?

$$t_{\text{cloud}} = \dfrac{S}{B} + \text{RTT} + c_{\text{cloud}}, \qquad t_{\text{edge}} = c_{\text{edge}}$$

- $S$ is the size of what you send, in megabits (Mb), and $B$ is the speed of the line, in Mb/s.
- $c$ is the time that each computer needs to think, in ms.

## Worked example 4: is that a cracked bottle?
<!-- bite: 3d5cb14a-b33f-4eb8-8b7f-9c30811871f0 -->

A camera over a bottling line takes a picture of 2 Mb. The line is 20 Mb/s, the round trip is 90 ms, and the cloud needs 15 ms to decide. A small computer beside the belt needs 120 ms.

**What we know:** $S = 2$ Mb, $B = 20$ Mb/s, RTT = 90 ms, $c_{\text{cloud}} = 15$ ms, $c_{\text{edge}} = 120$ ms. **What we want:** $t_{\text{cloud}} = ?$

Sending takes $2 \div 20 = 0.1$ s, which is 100 ms.

$$\begin{aligned}
t_{\text{cloud}} &= \text{sending} + \text{RTT} + c_{\text{cloud}} &&\text{put the values in} \\
t_{\text{cloud}} &= 100 + 90 + 15 &&\text{add the first two} \\
t_{\text{cloud}} &= 190 + 15 &&\text{add} \\
t_{\text{cloud}} &= \mathbf{205 \text{ ms}}
\end{aligned}$$

The weak computer wins with 120 ms, although its brain is 8 times slower. If the belt moves at 1 m/s, the bottle has gone 12 cm, and not 20 cm, when the answer comes.

Now turn it round. Teaching the model on a million pictures takes hours of heavy work, and nobody is waiting. That belongs in the cloud. So the usual pattern is: **learn in the cloud, decide at the edge**.

![Two bars of time. The cloud needs 100 milliseconds for sending, 90 for the round trip and 15 for thinking, 205 together. The edge needs 120 for thinking alone.](../images/ec-race.svg)

## Hybrid and multi-cloud
<!-- bite: 6325f534-7b49-4feb-b995-315ff664863b -->

> **Hybrid cloud is using your own machines and a public cloud together as one system. Multi-cloud is using the services of two or more public clouds.**

A bank that keeps its main ledger in its own building, and runs its app in a cloud, is hybrid. A shop that takes machines from one provider and data reports from another is multi-cloud.

Many firms are multi-cloud by accident: they bought a company, and it came with another cloud.

| Reason to use two | Is it a good one? |
| :-- | :-- |
| One has a service that is much better for one job | Yes, often |
| The law or a customer wants a certain country or provider | Yes |
| We must survive if a whole provider goes down | Sometimes. Two regions of one provider are much cheaper |
| "So that they can't raise our prices" | Weak. You also lose the discount for buying much in one place |

There are two ways to share the work. In **active-active** both clouds serve people all the time. In **active-passive** one serves, and the other waits, half asleep.

## Worked example 5: does a second cloud help?
<!-- bite: bfb6f83c-799d-4f2e-a277-c81e9ca9d3ce -->

Each cloud works 99.9% of the time. Something must notice the failure and switch people over, and this switch works 99.99% of the time.

**What we know:** $A = 0.999$ each, $A_{\text{switch}} = 0.9999$, one year is 8,760 h. **What we want:** $A_{\text{all}} = ?$, downtime $= ?$

$$\begin{aligned}
A_{\text{pair}} &= 1 - (1 - A)^2 &&\text{put the value in} \\
A_{\text{pair}} &= 1 - (1 - 0.999)^2 &&\text{subtract in the bracket} \\
A_{\text{pair}} &= 1 - 0.001^2 &&\text{square} \\
A_{\text{pair}} &= 1 - 0.000001 &&\text{subtract} \\
A_{\text{pair}} &= 0.999999
\end{aligned}$$

The switch and the pair must **both** work, so multiply:

$$\begin{aligned}
A_{\text{all}} &= A_{\text{pair}} \times A_{\text{switch}} &&\text{put the values in} \\
A_{\text{all}} &= 0.999999 \times 0.9999 &&\text{multiply} \\
A_{\text{all}} &= \mathbf{0.999899}
\end{aligned}$$

$$\begin{aligned}
\text{downtime} &= (1 - A_{\text{all}}) \times 8760 &&\text{put the value in} \\
\text{downtime} &= (1 - 0.999899) \times 8760 &&\text{subtract} \\
\text{downtime} &= 0.000101 \times 8760 &&\text{multiply} \\
\text{downtime} &= \mathbf{0.88 \text{ h}}
\end{aligned}$$

From 8.76 hours to about 53 minutes. But look: nearly all that is left comes from the **switch**. The thing that you add to be safe is now the thing that fails. And if both clouds use the same login service, it doesn't matter how many clouds you have.

![Two clouds side by side behind one switch. Either cloud is enough, but every request goes through the switch.](../images/ec-two.svg)

## The price of two clouds
<!-- bite: e1bbdf89-bf24-4c03-96fe-49c4de80ab55 -->

1. **Everything twice**: two sets of access rules, networks, alarms and bills, and people who know both.
2. **Egress**: keeping the copies equal means that data goes out all the time. 300 GB a month at \$0.09 is \$27, in each direction.
3. **The smallest common part**: to run anywhere, you may only use what both have. The best services of each are out.
4. **Slower joins**: a question that needs data from both must cross between them.

## Staying free to leave, without paying for two
<!-- bite: 5c4cc394-6b87-4e02-b735-794f77d72d68 -->

You can be ready to move without living in two places:

- pack the app in **containers**;
- describe the machines with **Terraform** (the tool is the same, but the files must be rewritten for each cloud);
- use open things where they are good enough: PostgreSQL, the S3 way of talking to storage;
- keep the provider's own calls in one module of your code;
- keep a backup outside the provider, and know how long it takes to load it elsewhere.

Then ask the honest question: what would leaving cost, and how likely is it? Some lock-in is worth it. A managed service that saves you a year of work is a good deal, even if it holds on to you a little.

## Deciding on one page
<!-- bite: 19ffe24f-e105-4d26-aa6c-977e2ba776e8 -->

1. Must the answer come in less than about 50 ms, or without the internet? **Edge.**
2. Is it the same file for many people? **CDN.**
3. Does it make much raw data, of which you need a little? **Filter at the edge**, and send the little.
4. Is it heavy work that nobody is waiting for? **Region.**
5. Must some data stay in the building or the country? **Hybrid**, or a provider with a place there.
6. Is one service elsewhere much better for one job? **Multi-cloud**, for that job only.
7. None of these? **One region, two zones, good backups.** Go home early.

## Common pitfalls
<!-- bite: 5dd9a048-6f06-4a68-9b65-cc5d323e7e6f -->

1. **Forgetting the way back.** Distance counts twice.
2. **Caching personal pages.**
3. **Moving the app to the edge and leaving the database far away.** Now the app crosses the ocean five times for one page.
4. **Forgetting the switch** in the availability.
5. **Edge boxes that nobody patches.**
6. **Two clouds "to be safe"**, with a team that can hardly look after one.

## Check your understanding
<!-- bite: 49c1e2f8-b0c6-4f44-82ab-ac9e916894e7 -->

1. <!-- q: mcq id="93b64aac" -->
   A server gets a processor that is twice as fast, but people far away hardly notice. Why?

   - [ ] Their phones are full
   - [x] Most of their waiting is distance
   - [ ] The new processor uses more power

   <details><summary>Answer</summary>

   Most of the waiting is the way there and back, several times. The processor doesn't shorten the cable.

   </details>

2. <!-- q: gap id="4dca61a3" answers="origin;hit" -->
   The server with the true copy is called the ___. When the near store already has the file, that is a cache ___.

   <details><summary>Answer</summary>

   Origin, and hit.

   </details>

3. <!-- q: mcq id="7420a7ce" -->
   Which answer must a CDN never keep for everybody?

   - [ ] The school's logo
   - [ ] The list of public holidays
   - [x] A parent's payment history

   <details><summary>Answer</summary>

   The payment history. It belongs to one person, and the next visitor would see it.

   </details>

4. <!-- q: mcq id="93fb4c14" -->
   A hospital keeps patient files on its own machines, and runs its booking page in a public cloud. What is this?

   - [x] Hybrid cloud
   - [ ] Multi-cloud
   - [ ] A CDN

   <details><summary>Answer</summary>

   Hybrid: its own machines and a public cloud together. Multi-cloud would be two public clouds.

   </details>

5. <!-- q: open id="a1e3f9d3" -->
   A farm has 200 soil sensors, and its internet fails every day. A pump must stop when the soil is wet. Where should each part of the work happen, and why?

   <details><summary>Answer</summary>

   The decision to stop the pump belongs at the edge, in a gateway on the farm, because it must also work when the internet is down. The gateway also gathers the readings and sends only a short summary, which saves data. The long history, the reports and the learning of better rules belong in the cloud, because they are heavy and nobody is waiting for them.

   </details>

## Check your understanding: worked problems
<!-- bite: 3ec84fd0-2e43-4afe-8021-815ae5124bee -->

1. <!-- q: exact id="27e910d2" answer="32" -->
   A data centre is 3,200 km away along the cable. Light travels 200 km in a millisecond in the fibre. What is the shortest possible round-trip time, in ms?

   <details><summary>Answer</summary>

   **What we know:** $d = 3200$ km, $v = 200$ km/ms. **What we want:** $t = ?$

   $$\begin{aligned}
   t &= \dfrac{2d}{v} &&\text{put the values in} \\
   t &= \dfrac{2 \times 3200}{200} &&\text{multiply on top} \\
   t &= \dfrac{6400}{200} &&\text{divide} \\
   t &= \mathbf{32 \text{ ms}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="4c61c568" answer="28" -->
   A near store answers in 8 ms, and a miss needs 100 ms more. The hit ratio is 0.8. What is the average waiting time, in ms?

   <details><summary>Answer</summary>

   **What we know:** $t_e = 8$ ms, $t_o = 100$ ms, $h = 0.8$. **What we want:** $t_{\text{avg}} = ?$

   $$\begin{aligned}
   t_{\text{avg}} &= t_e + (1 - h) \times t_o &&\text{put the values in} \\
   t_{\text{avg}} &= 8 + (1 - 0.8) \times 100 &&\text{subtract in the bracket} \\
   t_{\text{avg}} &= 8 + 0.2 \times 100 &&\text{multiply} \\
   t_{\text{avg}} &= 8 + 20 &&\text{add} \\
   t_{\text{avg}} &= \mathbf{28 \text{ ms}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="188fd35c" answer="140" -->
   A phone sends a picture of 1 Mb over a 10 Mb/s line. The round trip is 30 ms, and the cloud thinks for 10 ms. How long does the answer take, in ms?

   <details><summary>Answer</summary>

   **What we know:** $S = 1$ Mb, $B = 10$ Mb/s, RTT = 30 ms, $c = 10$ ms. **What we want:** $t = ?$

   Sending takes $1 \div 10 = 0.1$ s, which is 100 ms.

   $$\begin{aligned}
   t &= \text{sending} + \text{RTT} + c &&\text{put the values in} \\
   t &= 100 + 30 + 10 &&\text{add the first two} \\
   t &= 130 + 10 &&\text{add} \\
   t &= \mathbf{140 \text{ ms}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="033db6d3" answer="60" -->
   A shop's origin sends 400 GB a month to its customers. It puts a CDN in front, with a hit ratio of 0.85. How many GB does the origin still send?

   <details><summary>Answer</summary>

   **What we know:** 400 GB, $h = 0.85$. **What we want:** from the origin $= ?$

   $$\begin{aligned}
   \text{origin} &= (1 - h) \times \text{total} &&\text{put the values in} \\
   \text{origin} &= (1 - 0.85) \times 400 &&\text{subtract in the bracket} \\
   \text{origin} &= 0.15 \times 400 &&\text{multiply} \\
   \text{origin} &= \mathbf{60 \text{ GB}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: b6f9abd7-39fc-4ec1-ae6d-b1c9195079dd -->

1. <!-- card: id="8f4fc207" --> What is edge computing?

   <details><summary>Answer</summary>

   Computing and keeping data close to where the data is made or used, instead of only in a distant data centre.

   </details>

2. <!-- card: id="543d40bd" --> What is the shortest round-trip time over a distance d?

   <details><summary>Answer</summary>

   2d divided by 200 km per millisecond, the speed of light in fibre.

   </details>

3. <!-- card: id="7daeb262" --> What is the difference between hybrid cloud and multi-cloud?

   <details><summary>Answer</summary>

   Hybrid joins your own machines and a public cloud. Multi-cloud uses two or more public clouds.

   </details>

4. <!-- card: id="3ab0a6f6" --> Which work goes to the edge, and which to the cloud, in machine learning?

   <details><summary>Answer</summary>

   Learn in the cloud, where the power is. Decide at the edge, where the answer is needed.

   </details>

5. <!-- card: id="d913d002" --> What limits the availability of two clouds behind one switch?

   <details><summary>Answer</summary>

   The switch, and anything else that both of them share.

   </details>

## Practice — independent task
<!-- bite: e5b47c0a-f851-4459-a7fc-240b608be2fc -->

Measure your own distance to the cloud. You need a computer with a terminal, and no account.

1. Run `ping -c 10` to three websites: a Nigerian one, a big international one that uses a CDN, and a university in another continent. Write down the average times. (Some sites don't answer pings; choose another.)
2. For the university, find the distance on a map, and work out the shortest possible time. Divide your time by it.
3. Open a news site with your browser's developer tools (the Network tab). Find one picture whose response headers name a cache, such as `x-cache` or `cf-cache-status`. Was it a hit?
4. Choose an app that you use every day, and write which part of its work you would put on the phone, at the edge, and in the region.

**Done when:** you have a table with three times, one distance sum, one header that you found yourself, and one paragraph about the app.

## Before moving on
<!-- bite: 0f6c4ac2-e3c9-451e-8699-5f997c8b44ae -->

You are done when you can, with the lesson closed:

- [ ] Work out the shortest round trip for a distance.
- [ ] Find the average wait from a hit ratio.
- [ ] Decide between edge and cloud with a sum.
- [ ] Tell hybrid from multi-cloud, and give one good and one weak reason for two clouds.
- [ ] Work out the availability of two clouds with a switch.

You can now choose where every part of an app should live. Making all those machines by hand, one click at a time, would take for ever. **Next:** [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Provisioning and Terraform]].

## Related
<!-- bite: 8ffcbac4-6f45-4f54-bbf7-a37e4b2bd1e1 -->

- [[devops/02-networking-and-web/02-web-servers-and-proxies|Web Servers and Proxies]]: how a cache in front of a server works
- [[devops/08-cloud/02-serverless|Serverless]]: the functions that also run at the edge
- [[devops/11-delivery-and-advanced/04-cloud-design-patterns|Cloud Design Patterns]]: retries, timeouts and circuit breakers, for when a far place doesn't answer

## About this lesson
<!-- bite: 60186e27-6e1e-4c67-a8ea-d5377e0b2c7c -->

**Level:** Beginner to intermediate. **Covers:** latency from distance, CDNs and hit ratio, the places from device to region, filtering at the edge, edge against cloud, hybrid and multi-cloud, availability with a switch, and lock-in. Part of the LAG-SSG 559 (Cloud Computing) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. Prices and times are made up for teaching, except the speed of light. Every worked number is checked, and every picture drawn, by `scripts/diagrams/edge_cloud.py`.
