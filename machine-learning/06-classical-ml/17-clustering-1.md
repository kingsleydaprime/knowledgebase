---
id: 2758d4f4-9c70-41d7-be93-224f3e61d63f
---

# Clustering 1: Grouping Data Without Labels

Clustering groups similar data points together, without labels.

## Before you start
<!-- bite: 67fee50c-8277-4232-98c6-13de63f37f6d -->

You should know what unsupervised learning is ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|What ML Is]]) and how distance is measured ([[machine-learning/06-classical-ml/03-distance-measures|Distance Measures]]).

After this lesson you will be able to:

- say what clustering is for and what it outputs;
- name the five types of clustering methods with one algorithm each;
- pick a suitable type for a dataset from its pros and cons;
- run K-means by hand: assign each point, move each centroid, and stop when nothing changes.

## What clustering is
<!-- bite: 94413a81-5277-4ad2-a3d5-f5e990c9af22 -->

Clustering is an unsupervised machine learning technique that groups similar data points together into clusters (groups) based on their characteristics, without using any labeled data. The objective is to ensure that data points within the same cluster are more similar to each other than to those in different clusters, enabling the discovery of natural groupings and hidden patterns in complex datasets.

Earlier we saw that in unsupervised learning there are no known outputs, and one example was segmenting customers into groups. Clustering is the main technique for this.

Next: what clustering does, then the five kinds of clustering.

## What clustering does
<!-- bite: 79dac438-d088-4983-88f2-269f49188bde -->

- **Goal:** Discover the natural grouping or structure in unlabeled data without predefined categories.
- **How:** Data points are assigned to clusters based on similarity or distance measure.
- **Similarity measures:** Can include Euclidean distance, cosine similarity or other metrics depending on data type and clustering method.
- **Output:** Each group is assigned a cluster ID, representing shared characteristics within the cluster.

For example, if we have customer purchase data, clustering can group customers with similar shopping habits. These clusters can then be used for targeted marketing, personalized recommendations or customer segmentation.

## Types of Clustering Methods
<!-- bite: b04d0e2f-e48d-4bab-95e3-ad1d2dc8a39a -->

Clustering methods can be classified on the basis of how they form clusters. There are five types, and the next five bites take one each.

## Clustering type 1: centroid-based (partitioning methods)
<!-- bite: 6756a4fa-4cf2-4c69-99fd-3daac83a320d -->

Centroid-based clustering organizes data points around central prototypes called centroids, where each cluster is represented by the mean (or medoid) of its members. The number of clusters is specified in advance and the algorithm allocates points to the nearest centroid, making this technique efficient for spherical and similarly sized clusters but sensitive to outliers and initialization.

**Algorithms:**

- **K-means:** Iteratively assigns points to nearest centroid and recalculates centroids to minimize intra-cluster variance.
- **K-medoid:** Similar to K-means but uses actual data points (medoids) as centers, robust to outliers.

| Pros | Cons |
| --- | --- |
| Fast and scalable for large datasets | It requires pre-knowledge of K |
| Simple to implement and interpret | It is sensitive to initialization and outliers |
|  | It is not suitable for non-spherical clusters |

## Seeing K-Means
<!-- bite: c967f175-96ed-4703-8dbd-43e3a597476a -->

K-Means with k = 3 on 90 unlabelled points. Each point joins its nearest centroid (the crosses), each centroid moves to the mean of its points, and this repeats until nothing changes.

![K-Means with k = 3: ninety points coloured by their cluster, with a cross marking each cluster’s centroid.](../images/kmeans-clusters.svg)

## K-means step by step
<!-- bite: 944e0aba-e141-4796-ba6e-1dcbf8c64bdd -->

The picture above is the end result. Here is how K-means gets there, in four steps:

1. Choose k, and put k starting centroids somewhere (often at k of the points).
2. **Assign:** each point joins the centroid it is nearest to. Squared distances are enough to compare, as in [[machine-learning/06-classical-ml/01-k-nearest-neighbours-1|KNN]].
3. **Update:** each centroid moves to the mean of the points that joined it.
4. Repeat steps 2 and 3 until no point changes group. Then stop.

Next: four worked examples.

## Worked example 1: the first round
<!-- bite: a1317580-87dc-4c7c-aacb-8034b1e5ad16 -->

Six points: (1, 1), (2, 1), (0, 4), (5, 4), (6, 5), (4, 6). k = 2, and the centroids start at the first two points, $c_1 = (1, 1)$ and $c_2 = (2, 1)$.

**Assign.** Squared distance from each point to each centroid:

| Point | to $c_1 = (1, 1)$ | to $c_2 = (2, 1)$ | Joins |
|---|---|---|---|
| (1, 1) | 0 | 1 | $c_1$ |
| (2, 1) | 1 | 0 | $c_2$ |
| (0, 4) | 1 + 9 = 10 | 4 + 9 = 13 | $c_1$ |
| (5, 4) | 16 + 9 = 25 | 9 + 9 = 18 | $c_2$ |
| (6, 5) | 25 + 16 = 41 | 16 + 16 = 32 | $c_2$ |
| (4, 6) | 9 + 25 = 34 | 4 + 25 = 29 | $c_2$ |

Next: move each centroid to the middle of its new group.

## Example 1: moving the centroids
<!-- bite: 1dacaa12-1d6d-4f1e-a2b0-068a1b147cf9 -->

**Update.** $c_1$ moves to the mean of (1, 1) and (0, 4), which is (0.5, 2.5). $c_2$ moves to the mean of its four points: $\left(\frac{2 + 5 + 6 + 4}{4}, \frac{1 + 4 + 5 + 6}{4}\right) = (4.25, 4)$.

The start was poor (two centroids side by side), so (2, 1) is in the wrong group for now.

## Seeing example 1
<!-- bite: 800cd044-7d2e-4433-bc96-a8aadcf5ea9b -->

Grey crosses are the start. Coloured crosses are where each centroid moved after round 1.

![K-means round 1: six points, two starting centroids at (1, 1) and (2, 1). (1, 1) and (0, 4) join the first and its centroid moves to (0.5, 2.5); the other four join the second and its centroid moves to (4.25, 4).](../images/km1-ex1-first-round.svg)

## Worked example 2: until nothing changes
<!-- bite: 29d83533-d5e7-4009-ab3c-dcc0eaf74787 -->

**Round 2, assign** with the new centroids (0.5, 2.5) and (4.25, 4). The point that matters is (2, 1): its squared distance to $c_1$ is $1.5^2 + 1.5^2 = 4.5$, and to $c_2$ is $2.25^2 + 3^2 = 14.0625$. So it **switches** to $c_1$. Every other point stays where it was.

**Round 2, update.** $c_1$ = mean of (1, 1), (2, 1), (0, 4) = (1, 2). $c_2$ = mean of (5, 4), (6, 5), (4, 6) = (5, 5).

**Round 3.** Assign again: no point changes group, so the centroids don't move. K-means stops.

The final WCSS (total squared distance to own centroid) is $(1 + 2 + 5) + (1 + 1 + 2) = 12$.

## Seeing example 2
<!-- bite: fec88898-8875-403b-85b8-2fda4dd42b62 -->

The final groups, each point labelled with its squared distance to its own centroid.

![K-means converged: the first group (1, 1), (2, 1), (0, 4) around centroid (1, 2), with squared distances 1, 2 and 5; the second group (5, 4), (6, 5), (4, 6) around centroid (5, 5), with squared distances 1, 1 and 2. WCSS = 12.](../images/km1-ex2-converged.svg)

## Worked example 3: a bad start gets stuck
<!-- bite: 8e8e7aa7-a735-4c44-9633-ecbd072cd721 -->

Four points at the corners of a long rectangle: (0, 0), (0, 1), (4, 0), (4, 1). k = 2.

**Start at (0, 0) and (0, 1).** The bottom points join (0, 0) and the top points join (0, 1). Update: the centroids move to (2, 0) and (2, 1). Assign again: each point is still nearest its own centroid (2 against $\sqrt{5}$), so nothing changes. K-means stops with a **top/bottom** split. WCSS: every point is 2 away, so $4 \times 2^2 = 16$.

**Start at (0, 0) and (4, 0).** The left points join (0, 0) and the right ones (4, 0). Update: (0, 0.5) and (4, 0.5). Every point is 0.5 away: WCSS $= 4 \times 0.25 = 1$.

Same data, same k, but WCSS 16 against 1. K-means only finds a *local* best. That is why scikit-learn runs it several times from different starts (`KMeans(n_init=10)` tries 10) and keeps the lowest WCSS.

## Seeing example 3
<!-- bite: 694e494e-3ab3-4183-b340-058fa1ce17d1 -->

Left, the stuck run. Right, the good one.

![Four points at the corners of a 4 by 1 rectangle. Starting at (0, 0) and (0, 1), K-means splits top from bottom with WCSS 16 and stays stuck. Starting at (0, 0) and (4, 0), it splits left from right with WCSS 1.](../images/km1-ex3-bad-start.svg)

## Worked example 4: K-means against K-medoid
<!-- bite: 2315a912-59e3-427f-919f-4daede8e036b -->

One cluster holds the values 2, 3, 4, 5 and 40. The 40 is an outlier.

**K-means centre** (the mean): $\frac{2 + 3 + 4 + 5 + 40}{5} = \frac{54}{5} = 10.8$. That is nowhere near the four normal points.

**K-medoid centre**: the actual point with the smallest total distance to all the others.

| Candidate | Total distance | |
|---|---|---|
| 2 | 0 + 1 + 2 + 3 + 38 = 44 | |
| 3 | 1 + 0 + 1 + 2 + 37 = 41 | |
| 4 | 2 + 1 + 0 + 1 + 36 = **40** | smallest |
| 5 | 3 + 2 + 1 + 0 + 35 = 41 | |
| 40 | 38 + 37 + 36 + 35 + 0 = 146 | |

The medoid is 4, right among the normal points. That's what the table above means by "robust to outliers".

## Seeing example 4
<!-- bite: 91174f94-3bbb-41e0-9ebc-5142655730d6 -->

The mean is dragged towards 40. The medoid stays with the crowd.

![Values 2, 3, 4, 5 and 40 on a number line. The mean, 10.8, sits between the crowd and the outlier; the medoid, 4, sits in the crowd. Total distances: 2 → 44, 3 → 41, 4 → 40, 5 → 41, 40 → 146.](../images/km1-ex4-medoid.svg)

## Clustering type 2: density-based (model-based methods)
<!-- bite: e378a3fe-344d-41c7-94d3-cad6b28c81b1 -->

Density-based clustering defines clusters as contiguous regions of high data density separated by areas of lower density. This approach can identify clusters of arbitrary shapes, handles noise well and does not require predefining the number of clusters, though its effectiveness depends on chosen density parameters.

**Algorithms:**

- **DBSCAN** (Density Based Spatial Clustering of Application with Noise): Groups points with sufficient neighbors, labels sparse points as noise.
- **OPTICS** (Ordering Points To Identify Clustering Structure): Extends DBSCAN to handle varying densities.

| Pros | Cons |
| --- | --- |
| Handles clusters of varying shapes and sizes | Difficult to choose parameters like epsilon and min points |
| Effective on noisy datasets | Less effective for varying density clusters (except OPTICS) |
| Does not require cluster count upfront |  |

## Clustering type 3: connectivity-based (hierarchical)
<!-- bite: 960869c8-6f19-4ec0-853a-bbc8759699b1 -->

Connectivity-based clustering builds nested groupings of data by evaluating how data points are connected to their neighbors. It creates a **dendrogram**, a tree-like structure that reflects relationships at various granularity levels and does not require specifying clustering numbers in advance, but can be computationally intensive.

**Algorithms:**

- **Agglomerative (Hierarchical, bottom-up):** Start with each point as a cluster, iteratively merge closest clusters. It has no predict method.
- **Divisive (top-down):** Start with one cluster, iteratively split into smaller clusters.

A dendrogram is a visualization tool for hierarchical clustering that can handle multidimensional datasets.

| Pros | Cons |
| --- | --- |
| It provides a full hierarchy, easy to visualize | It is computationally intensive for large datasets |
| No need to specify number of clusters upfront | Merging/splitting decisions are irreversible |

## Clustering type 4: distribution-based
<!-- bite: 7dc00dcd-c28b-4be3-aa9c-1c53fca3055e -->

It assumes data is generated from a mixture of probability distributions such as Gaussian distributions and assigns points to clusters based on statistical likelihood. This method supports cluster with flexible shape and overlaps, but usually requires specifying the number of distributions.

**Algorithm:**

- **Gaussian Mixture Model (GMM):** Fits data as a weighted mixture of Gaussian distributions, assigns data points based on likelihood.

| Pros | Cons |
| --- | --- |
| Flexible cluster shapes | Requires specific number of components |
| Provides probabilistic membership | Computationally more expensive |
| Suitable for overlapping clusters | Sensitive to initialization |

## Clustering type 5: fuzzy
<!-- bite: 7b6c6d92-027b-4c94-ae9d-e4c4608e1999 -->

Fuzzy clustering extends traditional methods by allowing each data point to belong to multiple clusters with varying degrees of membership. This approach captures ambiguity and soft boundaries in data and is particularly useful when the clusters overlap or boundaries are not clear-cut.

**Algorithm:**

- **Fuzzy C-Means:** Similar to K-Means but with fuzzy memberships updated iteratively.

| Pros | Cons |
| --- | --- |
| Models data ambiguity explicitly | Choosing fuzziness parameter can be tricky |
| Useful for complex or imprecise data | Computational overhead compared to hard clustering |

## Applications of Clustering
<!-- bite: 62de6ce1-77ce-4328-b898-c4f0649a184a -->

- **Customer segmentation:** Grouping customers based on behaviour or demographics for targeted marketing and personalized services.
- **Anomaly detection:** Identifying outliers or fraudulent activities in finance, network security and sensor data.
- **Image segmentation:** Dividing images into meaningful parts for object detection, medical diagnostics or computer vision tasks.
- **Recommendation system:** Clustering user preferences to recommend movies, products or content tailored to different groups.
- **Market-basket analysis:** Discovering products frequently bought together to optimize store layouts and promotions.

## Check your understanding
<!-- bite: c0ad0a89-57fc-4f03-9f01-dac5ebbf320e -->

Try each one before you open the answer.

1. <!-- q: mcq id="f768530d" -->
   Which clustering type does not need the number of clusters upfront and labels sparse points as noise?

   - [ ] Centroid-based
   - [x] Density-based
   - [ ] Distribution-based
   - [ ] Fuzzy

   <details><summary>Answer</summary>

   Density-based clustering, for example DBSCAN.

   </details>

2. <!-- q: open id="88600d58" -->
   What is the difference between K-means and K-medoid?

   <details><summary>Answer</summary>

   K-means uses the mean of the cluster's points as its centre. K-medoid uses an actual data point (a medoid) as the centre, which makes it more robust to outliers.

   </details>

3. <!-- q: mcq id="27755bb8" -->
   In fuzzy clustering, how many clusters can one point belong to?

   - [ ] Exactly one
   - [x] More than one, each with a degree of membership

   <details><summary>Answer</summary>

   More than one, each with a degree of membership.

   </details>

4. <!-- q: gap id="81e825ad" answers="dendrogram" -->
   Fill in the gap. Hierarchical clustering produces a tree-like diagram called a ___.

   <details><summary>Answer</summary>

   A dendrogram. It shows how the points are grouped at every level, from single points up to one big cluster.

   </details>

5. <!-- q: mcq id="8145e0fb" -->
   Which algorithm fits the data as a mixture of Gaussian distributions?

   - [ ] DBSCAN
   - [ ] Agglomerative
   - [x] Gaussian Mixture Model (GMM)
   - [ ] Fuzzy C-Means

   <details><summary>Answer</summary>

   The GMM, which is distribution-based. It assigns each point by likelihood, so clusters can overlap.

   </details>

## Check your understanding: worked problems
<!-- bite: a291d550-bccd-496d-a2a1-ec03d1c3f7d0 -->

Work each one out on paper first, then answer.

1. <!-- q: mcq id="6c1f8a37" -->
   K-means has centroids $c_1 = (1, 1)$ and $c_2 = (6, 5)$. Which one does the point (3, 2) join?

   - [x] $c_1$
   - [ ] $c_2$

   <details><summary>Answer</summary>

   $c_1$. Squared distances: $4 + 1 = 5$ to $c_1$ and $9 + 9 = 18$ to $c_2$.

   </details>

2. <!-- q: gap id="a2d94e70" answers="4;4" -->
   Fill in the gaps. A cluster holds (2, 4), (4, 6) and (6, 2). After the update step its centroid is at (___, ___).

   <details><summary>Answer</summary>

   (4, 4). $\frac{2 + 4 + 6}{3} = 4$ and $\frac{4 + 6 + 2}{3} = 4$.

   </details>

3. <!-- q: exact id="f08b3c51" answer="2" -->
   A cluster holds (0, 0) and (2, 0), and its centroid is (1, 0). What is this cluster's WCSS?

   <details><summary>Answer</summary>

   2. Each point is 1 away, so $1^2 + 1^2 = 2$.

   </details>

4. <!-- q: exact id="3d7e6a29" answer="14" -->
   A cluster holds the values 1, 2, 3 and 50. Where does K-means put its centre?

   <details><summary>Answer</summary>

   14, the mean: $\frac{1 + 2 + 3 + 50}{4} = \frac{56}{4} = 14$. The outlier drags it far from 1, 2 and 3. A medoid would stay at 2 or 3.

   </details>

## Before moving on
<!-- bite: cd8625fa-b005-4c6b-b9c5-ff8d4f6b26c9 -->

Clustering groups similar unlabelled points. Centroid-based (K-means), density-based (DBSCAN), connectivity-based (hierarchical), distribution-based (GMM) and fuzzy (Fuzzy C-Means) form clusters in different ways.

**Next:** [[machine-learning/06-classical-ml/18-clustering-2|Clustering 2]]. K-Means needs us to choose k first, and clustering has no correct answers to compare with. Next: how to choose k and check the result.

## About this lesson
<!-- bite: 441e31d0-0c0b-43e3-a3bc-09bd018307bd -->

**Level:** Intermediate. **Covers:** what clustering is, the five types of clustering methods with their pros and cons, K-means worked by hand (a first round, convergence, a bad start that gets stuck, the mean against the medoid), and applications. Part 1 of 2 on clustering. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The new examples' numbers are asserted by `scripts/diagrams/ml_more_examples_4.py`.
