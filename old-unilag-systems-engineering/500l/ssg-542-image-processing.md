---
id: 93fbe61e-43ae-4e95-97ff-2b6af7a49cb4
kind: guide
---

# SSG 542: Image Processing

**This page lists every topic in SSG 542's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, second semester
- **Units:** 3 (The course outline lists this course as SSG 512.)
- **Status:** Elective (Artificial Intelligence and Mechatronics)

## Topics

1. [[image-processing/02-the-psychophysics-of-vision|The psychophysics of vision]]
2. [[image-processing/03-properties-of-images|Properties of images]]
3. [[image-processing/04-digitising-images|Digitising images]]
4. [[digital-signal-processing/02-sampling-and-aliasing|Sampling images]]
5. [[computer-graphics/02-graphics-systems-and-display-hardware|Displaying images]]
6. [[image-processing/05-geometric-processing|Geometric processing]]
7. [[image-processing/06-algebraic-processing|Algebraic processing]]
8. [[image-processing/07-spatial-filtering|Spatial filtering]]
9. [[image-processing/08-binary-image-analysis|Binary image analysis]]
10. [[image-processing/09-segmentation|Segmentation]]
11. [[image-processing/10-describing-lines-and-shapes|Describing lines and shapes]]
12. [[image-processing/11-representation|Representation]]
13. [[information-theory/03-source-coding-and-compression|Image coding]]
14. [[information-theory/05-channel-capacity-and-noise|Image transmission]]
15. [[image-processing/12-scene-analysis|Scene analysis]]
16. [[image-processing/13-image-processing-software-and-hardware|Software and hardware systems]]
17. [[machine-learning/09-computer-vision/01-cnns|Applications]]

## Sampling images

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[digital-signal-processing/02-sampling-and-aliasing#Sampling|Sampling]]**: Sampling records a signal's value at regular steps; for an image, at each pixel.
- **[[digital-signal-processing/02-sampling-and-aliasing#The Nyquist–Shannon sampling theorem|The Nyquist–Shannon theorem]]**: Sample at more than twice the highest frequency, or detail is lost.
- **[[digital-signal-processing/02-sampling-and-aliasing#Aliasing — what goes wrong|Aliasing]]**: Sampling too coarsely turns fine detail into false patterns.
- **[[digital-signal-processing/02-sampling-and-aliasing#Quantisation — the other approximation|Quantisation]]**: Each sample is rounded to one of a fixed number of levels, such as 256 grey levels.

## Displaying images

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[computer-graphics/02-graphics-systems-and-display-hardware#Ways of drawing a picture: raster scan|Raster scan]]**: The screen draws the image row by row, pixel by pixel.
- **[[computer-graphics/02-graphics-systems-and-display-hardware#Bitmap vs vector|Bitmap and vector graphics]]**: A bitmap stores every pixel; vector graphics store shapes and redraw them at any size.
- **[[computer-graphics/02-graphics-systems-and-display-hardware#Refresh rate|Refresh rate]]**: How many times a second the screen redraws the picture.

Quick checks at the end of each lesson: [[computer-graphics/02-graphics-systems-and-display-hardware#Check your understanding|Graphics Systems and Display Hardware]].

## Image coding

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[information-theory/03-source-coding-and-compression#Shannon's source coding theorem|The source coding theorem]]**: Data can't be compressed below its entropy without losing information.
- **[[information-theory/03-source-coding-and-compression#Huffman coding|Huffman coding]]**: Common symbols get short codes and rare ones long codes.
- **[[information-theory/03-source-coding-and-compression#Lossy compression|Lossy compression]]**: Throwing away detail the eye barely notices, as JPEG does.

## Image transmission

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[information-theory/05-channel-capacity-and-noise#Capacity|Channel capacity]]**: The highest rate a channel can carry data with as few errors as you like.
- **[[information-theory/05-channel-capacity-and-noise#Shannon–Hartley|Shannon–Hartley]]**: Capacity is $C = B \log_2(1 + S/N)$, where $B$ is the bandwidth and $S/N$ the signal-to-noise ratio.
- **[[information-theory/05-channel-capacity-and-noise#What noise actually is|Noise]]**: Random disturbance added to the signal on the way.

## Applications

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/09-computer-vision/01-cnns#The convolution operation|The convolution operation]]**: A convolution slides a small filter over the image to pick out edges and shapes.
- **[[machine-learning/09-computer-vision/01-cnns#Pooling — shrinking the representation|Pooling]]**: Pooling shrinks the image by keeping the strongest value in each small patch.

Practice questions written from the lessons, with worked answers:

- [[machine-learning/question-bank#The size of a convolutional layer|The size of a convolutional layer]]

Quick checks at the end of each lesson: [[machine-learning/09-computer-vision/01-cnns#Check your understanding|Convolutional Neural Networks (CNNs)]].

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
