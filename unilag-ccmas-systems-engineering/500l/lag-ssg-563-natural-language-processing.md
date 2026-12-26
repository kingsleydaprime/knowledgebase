---
id: e3115b03-75ec-47b2-b98b-448d14e26f0c
kind: guide
---

# LAG-SSG 563: Natural Language Processing

**This page is the contents of LAG-SSG 563: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 3
- **Status:** Elective
- **Option:** Option 2: Artificial Intelligence and Machine Learning Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|What NLP is, its history, applications and pipeline]]**
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#What NLP and embeddings are|What NLP and embeddings are]]
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#The core problem: text isn't numbers|The core problem: text isn't numbers]]
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Text preprocessing|Text preprocessing]]
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Embeddings — representing meaning|Embeddings — representing meaning]]
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Why embeddings matter downstream|Why embeddings matter downstream]]
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Modern NLP|Modern NLP]]
2. **[[natural-language-processing/02-tokenisation|Text preprocessing: tokenisation, stop words, stemming and lemmatisation]]**
   - [[natural-language-processing/02-tokenisation#What tokenisation is|What tokenisation is]]
   - [[natural-language-processing/02-tokenisation#Spaces are not enough|Spaces are not enough]]
   - [[natural-language-processing/02-tokenisation#Hard cases|Hard cases]]
   - [[natural-language-processing/02-tokenisation#Worked example 1: tokens, types and their ratio|Worked examples]] (2)
   - [[natural-language-processing/02-tokenisation#The word nobody has seen|The word nobody has seen]]
   - [[natural-language-processing/02-tokenisation#Worked example 3: how much of a message is lost?|Worked example 3: how much of a message is lost?]]
   - [[natural-language-processing/02-tokenisation#Subwords: pieces between a letter and a word|Subwords: pieces between a letter and a word]]
   - [[natural-language-processing/02-tokenisation#Byte-pair encoding: the method|Byte-pair encoding: the method]]
   - [[natural-language-processing/02-tokenisation#Worked example 4: learn five merges|Worked examples]] (2)
   - [[natural-language-processing/02-tokenisation#How big is the vocabulary?|How big is the vocabulary?]]
   - [[natural-language-processing/02-tokenisation#The same thing in code|The same thing in code]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#What normalising words is|What normalising words is]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Stop words|Stop words]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Worked example 1: remove the stop words|Worked example 1: remove the stop words]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#When you must keep them|When you must keep them]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Parts of a word|Parts of a word]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Stemming|Stemming]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Step 1a: plurals|Step 1a: plurals]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Counting the size of a stem|Counting the size of a stem]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Worked example 2: find three measures|Worked example 2: find three measures]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Step 1b: words in -ed and -ing|Step 1b: words in -ed and -ing]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Worked example 3: four words in -ing|Worked example 3: four words in -ing]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Where stemming goes wrong|Where stemming goes wrong]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Lemmatisation|Lemmatisation]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Worked example 4: stem against lemma|Worked example 4: stem against lemma]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Which one should you use?|Which one should you use?]]
   - [[natural-language-processing/03-stop-words-stemming-and-lemmatisation#Step 1 in code|Step 1 in code]]
3. **[[natural-language-processing/04-part-of-speech-tagging-1|Part-of-speech tagging and named entity recognition]]**
   - [[natural-language-processing/04-part-of-speech-tagging-1#What part-of-speech tagging is|What part-of-speech tagging is]]
   - [[natural-language-processing/04-part-of-speech-tagging-1#The tags|The tags]]
   - [[natural-language-processing/04-part-of-speech-tagging-1#Open and closed classes|Open and closed classes]]
   - [[natural-language-processing/04-part-of-speech-tagging-1#Worked example 1: tag a sentence by hand|Worked examples]] (2)
   - [[natural-language-processing/04-part-of-speech-tagging-1#The simplest tagger that learns|The simplest tagger that learns]]
   - [[natural-language-processing/04-part-of-speech-tagging-1#Worked example 3: which tag wins for "can"?|Worked example 3: which tag wins for "can"?]]
   - [[natural-language-processing/04-part-of-speech-tagging-1#How good is a tagger?|How good is a tagger?]]
   - [[natural-language-processing/04-part-of-speech-tagging-1#Worked example 4: tag a sentence and mark it|Worked examples]] (2)
   - [[natural-language-processing/04-part-of-speech-tagging-1#Words nobody has tagged before|Words nobody has tagged before]]
   - [[natural-language-processing/04-part-of-speech-tagging-1#The tagger in code|The tagger in code]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#What a hidden Markov model tagger is|What a hidden Markov model tagger is]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#The two kinds of clue|The two kinds of clue]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#The model and its two promises|The model and its two promises]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#Worked example 1: count the two kinds of clue|Worked example 1: count the two kinds of clue]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#Score a row of tags|Score a row of tags]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#Worked example 2: two rows for one sentence|Worked example 2: two rows for one sentence]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#Too many rows to try|Too many rows to try]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#The Viterbi algorithm|The Viterbi algorithm]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#Worked example 3: Viterbi on "water the plants"|Worked examples]] (3)
   - [[natural-language-processing/05-part-of-speech-tagging-2#Viterbi in code|Viterbi in code]]
   - [[natural-language-processing/05-part-of-speech-tagging-2#Where this model stops|Where this model stops]]
4. **[[natural-language-processing/07-n-gram-language-models|Language models: n-grams, evaluation and smoothing]]**
5. **[[natural-language-processing/10-parsing-1|Parsing: context-free grammars, dependency and constituency parsing]]**
6. **[[natural-language-processing/12-word-senses-and-disambiguation|Semantics: word sense disambiguation and similarity]]**
7. **[[natural-language-processing/14-sentiment-and-emotion|Sentiment analysis, emotion detection and topic modelling]]**
8. **[[machine-learning/06-classical-ml/17-naive-bayes-1|Naive Bayes classifiers]]**
   - [[machine-learning/06-classical-ml/17-naive-bayes-1#What naive Bayes is|What naive Bayes is]]
   - [[machine-learning/06-classical-ml/17-naive-bayes-1#Why naive Bayes is fast|Why naive Bayes is fast]]
   - [[machine-learning/06-classical-ml/17-naive-bayes-1#The three naive Bayes classifiers|The three naive Bayes classifiers]]
   - [[machine-learning/06-classical-ml/17-naive-bayes-1#The naive assumption, and when to use it|The naive assumption, and when to use it]]
   - [[machine-learning/06-classical-ml/17-naive-bayes-1#Scoring a class by hand|Scoring a class by hand]]
   - [[machine-learning/06-classical-ml/17-naive-bayes-1#The training counts|The training counts]]
   - [[machine-learning/06-classical-ml/17-naive-bayes-1#Worked example 1: both clues present|Worked examples]] (4)
   - [[machine-learning/06-classical-ml/18-naive-bayes-2#What multinomial naive Bayes is|What multinomial naive Bayes is]]
   - [[machine-learning/06-classical-ml/18-naive-bayes-2#Where you meet it every day|Where you meet it every day]]
   - [[machine-learning/06-classical-ml/18-naive-bayes-2#Three more terms: prior, likelihood and smoothing|Three more terms: prior, likelihood and smoothing]]
   - [[machine-learning/06-classical-ml/18-naive-bayes-2#The sample dataset|The sample dataset]]
   - [[machine-learning/06-classical-ml/18-naive-bayes-2#Bag of words: turning text into numbers|Bag of words: turning text into numbers]]
   - [[machine-learning/06-classical-ml/19-naive-bayes-3#What classifying by hand means|What classifying by hand means]]
   - [[machine-learning/06-classical-ml/19-naive-bayes-3#The core formula, in words first|The core formula, in words first]]
   - [[machine-learning/06-classical-ml/19-naive-bayes-3#Step 1: how common each class is|Step 1: how common each class is]]
   - [[machine-learning/06-classical-ml/19-naive-bayes-3#Step 2: how likely each word is in each class|Step 2: how likely each word is in each class]]
   - [[machine-learning/06-classical-ml/19-naive-bayes-3#Why we add one|Why we add one]]
   - [[machine-learning/06-classical-ml/19-naive-bayes-3#Step 3: scoring "Free cash bonus"|Step 3: scoring "Free cash bonus"]]
   - [[machine-learning/06-classical-ml/19-naive-bayes-3#Step 4: scoring "Tomorrow project meeting"|Step 4: scoring "Tomorrow project meeting"]]
   - [[machine-learning/06-classical-ml/19-naive-bayes-3#Worked example 3: a repeated word|Worked examples]] (2)
   - [[machine-learning/06-classical-ml/20-naive-bayes-4#What CountVectorizer and MultinomialNB are|What CountVectorizer and MultinomialNB are]]
   - [[machine-learning/06-classical-ml/20-naive-bayes-4#The five-step procedure|The five-step procedure]]
   - [[machine-learning/06-classical-ml/20-naive-bayes-4#The code, part 1: data and vectorizer|The code, part 1: data and vectorizer]]
   - [[machine-learning/06-classical-ml/20-naive-bayes-4#The code, part 2: train and predict|The code, part 2: train and predict]]
   - [[machine-learning/06-classical-ml/20-naive-bayes-4#A layman's guide to the code|A layman's guide to the code]]
   - [[machine-learning/06-classical-ml/20-naive-bayes-4#Why multinomial naive Bayes shines|Why multinomial naive Bayes shines]]
   - [[machine-learning/06-classical-ml/20-naive-bayes-4#Where it falls short|Where it falls short]]
9. **[[machine-learning/06-classical-ml/25-kernel-machines-1|Maximum entropy classifiers and support vector machines]]**
   - [[machine-learning/06-classical-ml/25-kernel-machines-1#What kernel machines are|What kernel machines are]]
   - [[machine-learning/06-classical-ml/25-kernel-machines-1#What a kernel function computes|What a kernel function computes]]
   - [[machine-learning/06-classical-ml/25-kernel-machines-1#Kernel Trick|Kernel Trick]]
   - [[machine-learning/06-classical-ml/25-kernel-machines-1#Worked example 1: lifting points so a line can split them|Worked examples]] (3)
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#What a support vector machine is|What a support vector machine is]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Kernel Methods in Support Vector Machine (SVM)|Kernel Methods in Support Vector Machine (SVM)]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#A kernelized SVM in action|A kernelized SVM in action]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Kernel Ridge Regression: A Regularized Approach|Kernel Ridge Regression: A Regularized Approach]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Applications of Kernel Methods|Applications of Kernel Methods]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Support vector machines in scikit-learn|Support vector machines in scikit-learn]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Worked example 1: the SVM's rule in numbers|Worked example 1: the SVM's rule in numbers]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Choosing between SVM, KNN and naive Bayes|Choosing between SVM, KNN and naive Bayes]]
10. **[[machine-learning/10-sequence-models-and-nlp/02-rnns-lstms-grus|Neural networks for NLP: RNNs and LSTMs]]**
   - [[machine-learning/10-sequence-models-and-nlp/02-rnns-lstms-grus#What RNNs, LSTMs and GRUs are|What RNNs, LSTMs and GRUs are]]
   - [[machine-learning/10-sequence-models-and-nlp/02-rnns-lstms-grus#Why sequences need special architectures|Why sequences need special architectures]]
   - [[machine-learning/10-sequence-models-and-nlp/02-rnns-lstms-grus#Recurrent Neural Networks (RNNs)|Recurrent Neural Networks (RNNs)]]
   - [[machine-learning/10-sequence-models-and-nlp/02-rnns-lstms-grus#The problem: long-range memory|The problem: long-range memory]]
   - [[machine-learning/10-sequence-models-and-nlp/02-rnns-lstms-grus#LSTMs and GRUs — gating fixes memory|LSTMs and GRUs — gating fixes memory]]
   - [[machine-learning/10-sequence-models-and-nlp/02-rnns-lstms-grus#Why transformers replaced them|Why transformers replaced them]]
11. **[[machine-learning/09-computer-vision/01-cnns|Convolutional neural networks]]**
   - [[machine-learning/09-computer-vision/01-cnns#What a CNN is|What a CNN is]]
   - [[machine-learning/09-computer-vision/01-cnns#Why not just use a plain fully-connected layer on raw pixels?|Why not just use a plain fully-connected layer on raw pixels?]]
   - [[machine-learning/09-computer-vision/01-cnns#The convolution operation|The convolution operation]]
   - [[machine-learning/09-computer-vision/01-cnns#Layers get more abstract with depth|Layers get more abstract with depth]]
   - [[machine-learning/09-computer-vision/01-cnns#Pooling — shrinking the representation|Pooling — shrinking the representation]]
   - [[machine-learning/09-computer-vision/01-cnns#Vision Transformers — the newer alternative|Vision Transformers — the newer alternative]]
   - [[machine-learning/09-computer-vision/01-cnns#Gotchas|Gotchas]]
12. **[[machine-learning/10-sequence-models-and-nlp/03-transformers-and-attention|Transformer models]]**
   - [[machine-learning/10-sequence-models-and-nlp/03-transformers-and-attention#What a transformer is|What a transformer is]]
   - [[machine-learning/10-sequence-models-and-nlp/03-transformers-and-attention#The core idea: attention|The core idea: attention]]
   - [[machine-learning/10-sequence-models-and-nlp/03-transformers-and-attention#Multi-head attention|Multi-head attention]]
   - [[machine-learning/10-sequence-models-and-nlp/03-transformers-and-attention#The full transformer block|The full transformer block]]
   - [[machine-learning/10-sequence-models-and-nlp/03-transformers-and-attention#Why transformers won|Why transformers won]]
   - [[machine-learning/10-sequence-models-and-nlp/03-transformers-and-attention#The families|The families]]
13. **[[natural-language-processing/16-machine-translation|Applications: translation, speech recognition, question answering, retrieval and generation]]**

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
