# Natural Language Processing

**Natural language processing (NLP) is getting computers to work with human language: reading, tagging, understanding and producing text and speech.**

It builds on [[machine-learning/index|Machine Learning]].

## Lessons

### Getting started

- [[natural-language-processing/00-introduction-to-natural-language-processing|00 — Introduction to Natural Language Processing]]: what NLP is, and what this subject covers. *Coming soon.*

### Part 1: preparing text

- [[natural-language-processing/01-what-nlp-is|01 — What NLP Is]]: the problems NLP solves, and why language is hard for computers. *Coming soon.*
- [[natural-language-processing/02-tokenisation|02 — Tokenisation]]: splitting text into words and pieces, and learning the pieces by counting.
- [[natural-language-processing/03-stop-words-stemming-and-lemmatisation|03 — Stop Words, Stemming and Lemmatisation]]: dropping the empty words, and turning the forms of a word into one.

### Part 2: tags and names

- [[natural-language-processing/04-part-of-speech-tagging-1|04 — Part-of-Speech Tagging 1: Tags and the Most-Frequent-Tag Tagger]]: labelling each word as a noun, verb and so on, with a tagger that only counts.
- [[natural-language-processing/05-part-of-speech-tagging-2|05 — Part-of-Speech Tagging 2: Hidden Markov Models and Viterbi]]: using the tag before as a clue, and finding the best tags for a whole sentence.
- [[natural-language-processing/06-named-entity-recognition|06 — Named Entity Recognition]]: finding the names of people, places and organisations, with BIO tags, and scoring the finder with F1.

### Part 3: language models

- [[natural-language-processing/07-n-gram-language-models|07 — N-gram Language Models]]: predicting the next word from the last one or two, by counting, and scoring whole sentences.
- [[natural-language-processing/08-evaluating-language-models|08 — Evaluating Language Models]]: testing a model fairly on new text, and perplexity: how puzzled the model was at each word.
- [[natural-language-processing/09-smoothing|09 — Smoothing]]: giving word pairs that were never seen a small chance: add-one, add-k, backoff and interpolation.

### Part 4: the shape of a sentence

- [[natural-language-processing/10-parsing-1|10 — Parsing 1: Grammars and Constituency Trees]]: splitting a sentence into phrases with a context-free grammar, choosing between two trees, and the CKY table.
- [[natural-language-processing/11-parsing-2|11 — Parsing 2: Dependency Trees]]: joining each word to the word it belongs to, a parser with three moves, and scoring it with UAS and LAS.

### Part 5: meaning

- [[natural-language-processing/12-word-senses-and-disambiguation|12 — Word Senses and Disambiguation]]: words with many meanings, and picking the right one with a dictionary (Lesk) or by counting (naive Bayes).
- [[natural-language-processing/13-word-similarity|13 — Word Similarity]]: measuring how alike two words are, and word embeddings. *Coming soon.*
- [[natural-language-processing/14-sentiment-and-emotion|14 — Sentiment and Emotion]]: sentiment analysis and emotion detection. *Coming soon.*
- [[natural-language-processing/15-topic-modelling|15 — Topic Modelling]]: finding the topics in a pile of documents. *Coming soon.*

### Part 6: applications

- [[natural-language-processing/16-machine-translation|16 — Machine Translation]]: translating between languages. *Coming soon.*
- [[natural-language-processing/17-speech-recognition|17 — Speech Recognition]]: turning speech into text. *Coming soon.*
- [[natural-language-processing/18-question-answering-and-retrieval|18 — Question Answering and Retrieval]]: finding answers in documents. *Coming soon.*
- [[natural-language-processing/19-text-generation|19 — Text Generation]]: producing text, up to today's large language models. *Coming soon.*

## Related

- [[machine-learning/index|Machine Learning]] · [[ai-engineering/index|AI Engineering]]

## About this subject

Planned on 2026-12-17 to cover topics from LAG-SSG 563 that nothing in the vault taught yet. Lessons 02 to 12 are written (2026-12-26); the others are still stubs. The two parsing lessons and the second tagging lesson were added on 2026-12-26.
