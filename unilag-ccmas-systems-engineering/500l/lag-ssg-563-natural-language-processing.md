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
   - [[natural-language-processing/06-named-entity-recognition#What named entity recognition is|What named entity recognition is]]
   - [[natural-language-processing/06-named-entity-recognition#The types|The types]]
   - [[natural-language-processing/06-named-entity-recognition#BIO tags: names as word tags|BIO tags: names as word tags]]
   - [[natural-language-processing/06-named-entity-recognition#Worked example 1: tag a sentence|Worked examples]] (2)
   - [[natural-language-processing/06-named-entity-recognition#A list of names|A list of names]]
   - [[natural-language-processing/06-named-entity-recognition#Worked example 3: the longest match|Worked example 3: the longest match]]
   - [[natural-language-processing/06-named-entity-recognition#Clues around a name|Clues around a name]]
   - [[natural-language-processing/06-named-entity-recognition#Worked example 4: the man or the company?|Worked example 4: the man or the company?]]
   - [[natural-language-processing/06-named-entity-recognition#Is it right? Precision and recall|Is it right? Precision and recall]]
   - [[natural-language-processing/06-named-entity-recognition#F1: one number for both|F1: one number for both]]
   - [[natural-language-processing/06-named-entity-recognition#Worked example 5: score a name finder|Worked example 5: score a name finder]]
   - [[natural-language-processing/06-named-entity-recognition#Why not just use accuracy?|Why not just use accuracy?]]
   - [[natural-language-processing/06-named-entity-recognition#A name finder in code|A name finder in code]]
   - [[natural-language-processing/06-named-entity-recognition#Where lists and clues stop|Where lists and clues stop]]
4. **[[natural-language-processing/07-n-gram-language-models|Language models: n-grams, evaluation and smoothing]]**
   - [[natural-language-processing/07-n-gram-language-models#What a language model is|What a language model is]]
   - [[natural-language-processing/07-n-gram-language-models#Two jobs for a language model|Two jobs for a language model]]
   - [[natural-language-processing/07-n-gram-language-models#A sentence is a chain of guesses|A sentence is a chain of guesses]]
   - [[natural-language-processing/07-n-gram-language-models#N-grams|N-grams]]
   - [[natural-language-processing/07-n-gram-language-models#Worked example 1: cut a sentence|Worked example 1: cut a sentence]]
   - [[natural-language-processing/07-n-gram-language-models#Forget all but the last word|Forget all but the last word]]
   - [[natural-language-processing/07-n-gram-language-models#The bigram probability|The bigram probability]]
   - [[natural-language-processing/07-n-gram-language-models#Worked example 2: count the pairs|Worked example 2: count the pairs]]
   - [[natural-language-processing/07-n-gram-language-models#The whole model in one table|The whole model in one table]]
   - [[natural-language-processing/07-n-gram-language-models#Worked example 3: score two sentences|Worked examples]] (3)
   - [[natural-language-processing/07-n-gram-language-models#Let it write|Let it write]]
   - [[natural-language-processing/07-n-gram-language-models#A bigram model in code|A bigram model in code]]
   - [[natural-language-processing/07-n-gram-language-models#What it can't do|What it can't do]]
   - [[natural-language-processing/08-evaluating-language-models#What evaluating a language model is|What evaluating a language model is]]
   - [[natural-language-processing/08-evaluating-language-models#Two ways to test|Two ways to test]]
   - [[natural-language-processing/08-evaluating-language-models#Divide the corpus in three|Divide the corpus in three]]
   - [[natural-language-processing/08-evaluating-language-models#Worked example 1: cut a corpus|Worked example 1: cut a corpus]]
   - [[natural-language-processing/08-evaluating-language-models#Perplexity: how many ways to go?|Perplexity: how many ways to go?]]
   - [[natural-language-processing/08-evaluating-language-models#The formula|The formula]]
   - [[natural-language-processing/08-evaluating-language-models#Worked example 2: phone numbers|Worked examples]] (3)
   - [[natural-language-processing/08-evaluating-language-models#Surprise in bits|Surprise in bits]]
   - [[natural-language-processing/08-evaluating-language-models#Worked example 5: add instead of multiplying|Worked example 5: add instead of multiplying]]
   - [[natural-language-processing/08-evaluating-language-models#What real numbers look like|What real numbers look like]]
   - [[natural-language-processing/08-evaluating-language-models#Is the comparison fair?|Is the comparison fair?]]
   - [[natural-language-processing/08-evaluating-language-models#Perplexity in code|Perplexity in code]]
   - [[natural-language-processing/08-evaluating-language-models#What perplexity doesn't tell you|What perplexity doesn't tell you]]
   - [[natural-language-processing/09-smoothing#What smoothing is|What smoothing is]]
   - [[natural-language-processing/09-smoothing#Where the zeros come from|Where the zeros come from]]
   - [[natural-language-processing/09-smoothing#Add one to every count|Add one to every count]]
   - [[natural-language-processing/09-smoothing#Worked example 1: a pair nobody has said|Worked examples]] (3)
   - [[natural-language-processing/09-smoothing#Add-one takes too much|Add-one takes too much]]
   - [[natural-language-processing/09-smoothing#Worked example 4: a smaller spoon|Worked example 4: a smaller spoon]]
   - [[natural-language-processing/09-smoothing#Ask a shorter memory|Ask a shorter memory]]
   - [[natural-language-processing/09-smoothing#Interpolation: mix the two|Interpolation: mix the two]]
   - [[natural-language-processing/09-smoothing#Worked example 5: mix them|Worked example 5: mix them]]
   - [[natural-language-processing/09-smoothing#Count the friends, not the visits|Count the friends, not the visits]]
   - [[natural-language-processing/09-smoothing#A word nobody has met|A word nobody has met]]
   - [[natural-language-processing/09-smoothing#Which one should you use?|Which one should you use?]]
   - [[natural-language-processing/09-smoothing#Smoothing in code|Smoothing in code]]
5. **[[natural-language-processing/10-parsing-1|Parsing: context-free grammars, dependency and constituency parsing]]**
   - [[natural-language-processing/10-parsing-1#What parsing is|What parsing is]]
   - [[natural-language-processing/10-parsing-1#Words that belong together|Words that belong together]]
   - [[natural-language-processing/10-parsing-1#Worked example 1: find the constituents|Worked example 1: find the constituents]]
   - [[natural-language-processing/10-parsing-1#Names for the phrases|Names for the phrases]]
   - [[natural-language-processing/10-parsing-1#A grammar is a list of rules|A grammar is a list of rules]]
   - [[natural-language-processing/10-parsing-1#Our small grammar|Our small grammar]]
   - [[natural-language-processing/10-parsing-1#Worked example 2: from S down to the words|Worked examples]] (2)
   - [[natural-language-processing/10-parsing-1#More phrases, many more trees|More phrases, many more trees]]
   - [[natural-language-processing/10-parsing-1#Give every rule a probability|Give every rule a probability]]
   - [[natural-language-processing/10-parsing-1#Worked example 4: choose a tree|Worked example 4: choose a tree]]
   - [[natural-language-processing/10-parsing-1#The CKY table|The CKY table]]
   - [[natural-language-processing/10-parsing-1#Worked example 5: fill in a table|Worked example 5: fill in a table]]
   - [[natural-language-processing/10-parsing-1#CKY in code|CKY in code]]
   - [[natural-language-processing/10-parsing-1#Where this kind of parser stops|Where this kind of parser stops]]
   - [[natural-language-processing/11-parsing-2#What a dependency tree is|What a dependency tree is]]
   - [[natural-language-processing/11-parsing-2#Heads and dependents|Heads and dependents]]
   - [[natural-language-processing/11-parsing-2#Names on the arrows|Names on the arrows]]
   - [[natural-language-processing/11-parsing-2#Worked example 1: draw the arrows|Worked example 1: draw the arrows]]
   - [[natural-language-processing/11-parsing-2#Three rules for a tree|Three rules for a tree]]
   - [[natural-language-processing/11-parsing-2#Worked example 2: the torch again|Worked example 2: the torch again]]
   - [[natural-language-processing/11-parsing-2#From phrases to arrows|From phrases to arrows]]
   - [[natural-language-processing/11-parsing-2#Worked example 3: turn a tree into arrows|Worked example 3: turn a tree into arrows]]
   - [[natural-language-processing/11-parsing-2#When arrows cross|When arrows cross]]
   - [[natural-language-processing/11-parsing-2#A parser with a stack|A parser with a stack]]
   - [[natural-language-processing/11-parsing-2#Worked example 4: parse with three moves|Worked example 4: parse with three moves]]
   - [[natural-language-processing/11-parsing-2#How does it choose, and how long does it take?|How does it choose, and how long does it take?]]
   - [[natural-language-processing/11-parsing-2#Score a parser: UAS and LAS|Score a parser: UAS and LAS]]
   - [[natural-language-processing/11-parsing-2#Worked example 5: score a tree|Worked example 5: score a tree]]
   - [[natural-language-processing/11-parsing-2#The parser in code|The parser in code]]
   - [[natural-language-processing/11-parsing-2#Phrases or arrows?|Phrases or arrows?]]
6. **[[natural-language-processing/12-word-senses-and-disambiguation|Semantics: word sense disambiguation and similarity]]**
   - [[natural-language-processing/12-word-senses-and-disambiguation#What a word sense is|What a word sense is]]
   - [[natural-language-processing/12-word-senses-and-disambiguation#Strangers and cousins|Strangers and cousins]]
   - [[natural-language-processing/12-word-senses-and-disambiguation#A dictionary for computers|A dictionary for computers]]
   - [[natural-language-processing/12-word-senses-and-disambiguation#The task: choose a sense|The task: choose a sense]]
   - [[natural-language-processing/12-word-senses-and-disambiguation#Worked example 1: always the same answer|Worked example 1: always the same answer]]
   - [[natural-language-processing/12-word-senses-and-disambiguation#Use the dictionary: the Lesk method|Use the dictionary: the Lesk method]]
   - [[natural-language-processing/12-word-senses-and-disambiguation#Worked example 2: a bank that lends|Worked examples]] (5)
   - [[natural-language-processing/12-word-senses-and-disambiguation#Three good habits of words|Three good habits of words]]
   - [[natural-language-processing/12-word-senses-and-disambiguation#Lesk in code|Lesk in code]]
   - [[natural-language-processing/12-word-senses-and-disambiguation#How good can it get?|How good can it get?]]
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
