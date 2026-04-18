# Analysis

## 1. Which city had the highest inefficiency ratio?

In my measurements, Sendai had the highest inefficiency ratio at 17.47. The great-circle distance from my location to Sendai was about 10,467 km, which gives a theoretical minimum RTT of about 104.7 ms, but the measured median RTT was 1829.1 ms.

Based on submarinecablemap.com, Sendai is served by the Japan Information Highway (JIH), a domestic Japanese submarine cable system. That means the large gap does not necessarily imply weak cable infrastructure at Sendai itself. A more likely explanation is that my traffic followed normal ISP transit and peering paths rather than anything close to a shortest-possible route. After that, the requests still had to reach a university web server, so the measured HTTP RTT also includes server-side delay and campus-network delay, not just propagation through fiber.

## 2. Which city was closest to the theoretical minimum?

Among the measured targets, Canberra was closest to the theoretical minimum in my dataset, with an inefficiency ratio of 11.22. Its distance was about 16,469 km, its theoretical minimum RTT was 164.7 ms, and the measured median RTT was 1847.4 ms.

Even though Canberra was the closest to the lower bound in my results, it was still far above the physical minimum. This suggests that real web RTT is shaped by routing policy, peering, and application-layer delay in addition to geographic distance. So Canberra was not efficient in an absolute sense. It was simply the least inefficient result in this dataset.

## 3. Why does Africa often route through Europe first, and what would need to change to fix it?

Africa often routes through Europe first because many African networks were historically built around Europe-facing transit and peering relationships. In other words, traffic was often exchanged through European hubs instead of being handed off regionally within Africa. Even with newer submarine cables, that pattern can still remain if the routing and peering relationships do not change.

To improve this, African networks would need more direct intra-African peering, stronger regional IXPs, and more terrestrial fiber connecting networks across the continent. More submarine cables help, but they are not enough by themselves. The bigger issue is whether traffic can be exchanged locally and regionally instead of defaulting to Europe first.
