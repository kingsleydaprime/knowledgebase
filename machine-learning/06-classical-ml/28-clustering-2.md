---
id: 19f349a7-e42f-43a1-8f04-b861ef562e86
---

# Clustering 2: Four More Kinds of Clustering

K-means makes round groups around centres. But what if the data isn't shaped like that? There are other kinds of clustering.

## Before you start
<!-- bite: 9e167186-0ce5-45a2-a58c-8b338bd534f4 -->

Read [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]] first.

After this lesson you will be able to:

- name the four other kinds of clustering, with one algorithm each;
- give the pros and cons of each kind;
- pick a suitable kind of clustering for a dataset.

## What the other kinds of clustering are
<!-- bite: fba96daa-d998-4fda-ba5a-bf24cfe70625 -->

K-means forms round groups around centroids, but data isn't always shaped like that. Four other kinds of clustering build groups differently: by how crowded the points are, by joining the nearest groups step by step, by fitting distributions, or by letting a point belong to several groups at once.

Next: each kind with its algorithms, pros and cons, then where clustering is used.

## Clustering type 2: density-based (model-based methods)
<!-- bite: e378a3fe-344d-41c7-94d3-cad6b28c81b1 -->

But what does density mean for data? Simply how crowded the points are in one area.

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

"Gaussian" is back from [[machine-learning/04-probability-and-statistics/01-distributions|Distributions]]. In short: it's the bell curve, where most values sit near the middle and fewer and fewer sit further out.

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

But what does fuzzy mean here? That a point doesn't have to pick just one group.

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
<!-- bite: e1d3a6b9-3e9f-4617-b72f-3a6c50372b9a -->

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

2. <!-- q: mcq id="27755bb8" -->
   In fuzzy clustering, how many clusters can one point belong to?

   - [ ] Exactly one
   - [x] More than one, each with a degree of membership

   <details><summary>Answer</summary>

   More than one, each with a degree of membership.

   </details>

3. <!-- q: gap id="81e825ad" answers="dendrogram" -->
   Fill in the gap. Hierarchical clustering produces a tree-like diagram called a ___.

   <details><summary>Answer</summary>

   A dendrogram. It shows how the points are grouped at every level, from single points up to one big cluster.

   </details>

4. <!-- q: mcq id="8145e0fb" -->
   Which algorithm fits the data as a mixture of Gaussian distributions?

   - [ ] DBSCAN
   - [ ] Agglomerative
   - [x] Gaussian Mixture Model (GMM)
   - [ ] Fuzzy C-Means

   <details><summary>Answer</summary>

   The GMM, which is distribution-based. It assigns each point by likelihood, so clusters can overlap.

   </details>

## Flashcards
<!-- bite: 52b5b64d-a851-40e7-b4f3-770318a2b6ab -->

1. <!-- card: id="1d7b2e2a" --> Name the five kinds of clustering.

   <details><summary>Answer</summary>

   Centroid-based, density-based, connectivity-based (hierarchical), distribution-based and fuzzy.

   </details>

2. <!-- card: id="dbdca975" --> How does density-based clustering define a cluster?

   <details><summary>Answer</summary>

   As a connected region where points are crowded together, separated from other clusters by sparser areas. The clusters can be any shape.

   </details>

3. <!-- card: id="a141d0be" --> What does DBSCAN stand for?

   <details><summary>Answer</summary>

   Density-Based Spatial Clustering of Applications with Noise.

   </details>

4. <!-- card: id="c1eb5015" --> What does OPTICS add to DBSCAN?

   <details><summary>Answer</summary>

   It handles clusters of different densities.

   </details>

5. <!-- card: id="40065a81" --> What is the difference between agglomerative and divisive clustering?

   <details><summary>Answer</summary>

   Agglomerative is bottom-up: every point starts as its own cluster and the closest clusters merge. Divisive is top-down: one cluster keeps splitting.

   </details>

6. <!-- card: id="87034ff1" --> Name two drawbacks of hierarchical clustering.

   <details><summary>Answer</summary>

   It is slow on large datasets, and a merge or split can't be undone.

   </details>

7. <!-- card: id="bb0ab04f" --> What does a Gaussian mixture model give that K-means doesn't?

   <details><summary>Answer</summary>

   A probability of belonging to each cluster, and clusters that can be different shapes and overlap.

   </details>

8. <!-- card: id="acfcf669" --> Name four uses of clustering.

   <details><summary>Answer</summary>

   Customer segmentation, anomaly detection, image segmentation, recommendation systems, market-basket analysis (any four).

   </details>

## Before moving on
<!-- bite: e5461a37-cd9a-4f1f-95b4-0439443db2ea -->

Centroid-based (K-means), density-based (DBSCAN), connectivity-based (hierarchical), distribution-based (GMM) and fuzzy (Fuzzy C-Means) clustering form groups in different ways, so the right one depends on the shape of your data.

**Next:** [[machine-learning/06-classical-ml/29-clustering-3|Clustering 3]]. Clustering has no correct answers to compare with, and K-means needs k chosen first. Next: how to choose k and check the result.

## About this lesson
<!-- bite: a0ac4b96-66dc-460f-bf51-fbc1467e5c0e -->

**Level:** Intermediate. **Covers:** density-based, connectivity-based, distribution-based and fuzzy clustering with their pros and cons, and applications of clustering. Part 2 of 3 on clustering. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; headings, links and checks were added. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
