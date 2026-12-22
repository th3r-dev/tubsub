# Catching New Bad Links: A Method and Evaluation Protocol for Machine Learning on Malicious URLs

## Abstract

Attackers use URLs to deliver phishing pages, malware and scams. Blocklists stop only URLs that someone has already reported. Machine learning can score a URL that no list has seen, but published results are hard to compare. This paper reviews the main feature groups and model families for malicious URL detection. It then defines an evaluation protocol based on time-ordered splits, realistic class ratios and an explicit cost for false positives. We also describe threats that remain, including adversarial URLs, concept drift and privacy risk. We report no experimental results.

## 1 Introduction

A link is a cheap way to attack someone, since the victim only has to click. It may arrive by email, text message, social media or a printed QR code. The page behind it may ask for a password or offer a fake download.

The first defence is often a blocklist. A browser, mail gateway or DNS resolver keeps a list of known bad URLs or domains and refuses them. Lookups are fast and easy to explain.

A blocklist has a built-in delay. A URL must exist, reach a victim or a crawler, get reported and get checked before it appears on a list. Attackers can register a new domain, run one campaign and move on inside that window. Small changes to a path or query string can also defeat exact matching. Sheng et al. studied phishing blocklists and found that coverage of very new phishing URLs was weak.

Machine learning offers a second layer. A model learns patterns from labelled URLs and can score a new one before any report exists. It can also be wrong. A missed phishing page may cost a user their account, while a blocked payroll site may stop a company from working.

This paper asks a practical question. How should a team build and test a URL classifier so that the test result says something about real use? We organise features and models by what they need and cost, and give a protocol that limits optimistic results.

We treat the task as binary classification, where a threshold turns a score into "allow" or "block".

## 2 Related work

Ma et al. (2009a) showed in "Beyond Blacklists" that lexical and host-based features of a URL can support automatic detection of malicious web sites. In related work, the same authors applied online learning to the problem (Ma et al., 2009b).

Other systems looked beyond the URL string. Canali et al. (2011) built Prophiler, a fast filter that uses features of the page and URL to decide which pages deserve costly dynamic analysis. Thomas et al. (2011) described Monarch, a service that crawls URLs submitted by web services and classifies them as spam or not in real time.

Sahoo, Liu and Hoi (2017) surveyed the field. They group work by feature representation and learning algorithm, and discuss open problems.

Deep learning reduced the need for hand-made features. Le et al. (2018) proposed URLNet, which applies convolutional networks to both the characters and the words of a URL and learns the representation during training. Transformer encoders, introduced by Vaswani et al. (2017) and popularised for pretraining by BERT (Devlin et al., 2019), are a natural next candidate for URL text.

Axelsson (2000) showed how the base-rate fallacy limits intrusion detection: when attacks are rare, even a small false positive rate can swamp the true alarms. Pendlebury et al. (2019) studied malware classification and showed that spatial and temporal bias in experiments can inflate results. We apply both lessons to URLs.

## 3 Features

### 3.1 Lexical features

Lexical features come from the URL text alone. Simple counts include total length, host length, path depth and the number of dots, hyphens, digits and special characters. Flags can record an IP address used as the host, a port number, an "@" sign, percent encoding or a punycode label. Token features split the host and path on delimiters and record which words appear. A brand name in a subdomain can signal imitation. Character n-grams and character entropy can capture random-looking strings.

These features are fast and private, because nothing is sent to the target. Their weakness is that the attacker fully controls the string. A hacked honest site can also host a bad page.

### 3.2 Host-based features

Host-based features describe where the URL points. Examples are domain age and registrar from WHOIS or RDAP records. Others are DNS records, hosting network and location, and TLS certificate issuer and age.

Such data is harder to fake than a string. A new domain on shared hosting with a new certificate may deserve attention. Each signal is weak alone, and lookups add delay or fail. A researcher must record host data at the moment the URL is first seen. Later queries describe a different world, and a dead domain can reveal the label.

### 3.3 Content-based features

Content-based features require fetching the page. They include HTML structure, form targets, password fields, links to other domains, script behaviour, redirects, and visual similarity to known brands. They can expose a phishing page that has a clean-looking address.

They are the most costly and the most exposed. A crawler must run in an isolated environment. Attackers can cloak, showing harmless content to scanners and the attack to real victims.

A sensible design is a cascade. A lexical model scores every URL. Only uncertain cases go on to host lookups, and only a smaller set goes to content analysis. Stage thresholds are fixed on validation data.

## 4 Models

We propose comparing four families on the same splits. The simple ones show what added complexity buys.

### 4.1 Logistic regression

Logistic regression combines features with a linear weight for each and returns a probability-like score. With sparse token and n-gram features it can handle a very large vocabulary. L1 or L2 regularisation controls overfitting. Training is cheap, so frequent retraining is practical, and stochastic updates allow online learning. Analysts can read the weights. It misses feature interactions unless someone adds them.

### 4.2 Tree ensembles

Random forests (Breiman, 2001) average many trees trained on resampled data. Gradient boosting (Friedman, 2001) adds trees that correct earlier errors, and XGBoost (Chen and Guestrin, 2016) is a widely used implementation. Ensembles handle mixed numeric and categorical features, capture interactions and need little scaling. They suit hand-made lexical and host features.

### 4.3 Character-level CNN

A character-level convolutional network reads the URL as a sequence of characters. Filters of several widths detect local patterns, such as a misspelled brand or a random run of letters. The network needs no hand-made features and handles unseen words. URLNet adds a word-level branch to the character branch. The costs are more labelled data, more compute and weaker explanations. The maximum input length and the truncation side must be reported, since the end of a long path can matter.

### 4.4 Transformer encoders

A transformer encoder uses self-attention, so any position in the URL can influence any other. One option is to fine-tune a pretrained text encoder. Another is to pretrain a small encoder on unlabelled URLs with masked tokens or characters, then fine-tune it. The tokeniser choice needs testing on URLs. The gain over a CNN is an open question for any given dataset, and latency and memory must be reported beside accuracy.

For all four families, hyperparameters are tuned on the validation period only. Each neural model is trained with several random seeds, and the spread is reported.

## 5 Evaluation protocol

### 5.1 Public datasets

ISCX-URL2016 from the University of New Brunswick contains benign URLs and several malicious categories, and it was used by Mamun et al. (2016). PhishTank supplies reported and verified phishing URLs. URLhaus, run by abuse.ch, shares URLs used to distribute malware. Tranco (Le Pochat et al., 2019) is a research-oriented ranking of popular domains that can seed benign samples.

Sources create traps. If benign URLs are bare home pages and malicious URLs have long paths, a model learns path length and looks excellent. Benign samples should include deep paths and query strings from the same period. Each study should report its sources, collection dates, licence terms, label rules and filtering steps.

### 5.2 Cleaning and time-based split

Normalise URLs in one documented way, remove duplicates, resolve or drop conflicting labels, and keep first-seen times.

Split by time. The training set comes from the earliest period, validation from a later one and test from the latest. No test information may shape the vocabulary, scaling, feature selection or threshold. A random split can place near-copies from one campaign on both sides and reward memorising. We also suggest a second test that removes every registered domain seen in training. It measures how well the model handles new hosts. A public set without timestamps cannot support a time split, and the study should say so.

### 5.3 Class imbalance

In real traffic, malicious URLs are usually a small share. Training may use class weights or sampling to help the model learn the rare class. The test set must keep a realistic ratio, or the results must be re-weighted to an assumed ratio that is stated. Report several ratios.

### 5.4 Metrics

Let TP, FP, FN and TN be true positives, false positives, false negatives and true negatives, with "malicious" as the positive class. Precision is TP / (TP + FP). Recall is TP / (TP + FN). F1 is 2 × precision × recall / (precision + recall). The false positive rate is FP / (FP + TN).

Accuracy alone misleads under imbalance, because allowing everything can score high. Report precision, recall and F1 at the chosen threshold, plus the precision-recall curve. Saito and Rehmsmeier (2015) argue that this curve is more informative than the ROC curve on imbalanced data. Also report recall at a fixed low false positive rate.

A worked example shows why the ratio matters. These are assumed values, not measurements. Suppose 0.1% of URLs are malicious, recall is 90% and the false positive rate is 0.1%. Then precision is 0.0009 / (0.0009 + 0.000999), or about 47%. Roughly half of all blocks would be wrong, despite a false positive rate that sounds small.

### 5.5 False positive cost

Choose the threshold from costs. Let c_FP be the cost of blocking a good URL and c_FN the cost of allowing a bad one. On validation data, pick the threshold that minimises c_FP × FP + c_FN × FN at the assumed class ratio. A quarantined email costs less than a DNS block with no way through. Report the expected number of false alarms per day for a stated traffic volume.

Also report latency, memory use and hardware.

## 6 Limits and threats

### 6.1 Adversarial URLs

Attackers can probe a detector and adapt. They may shorten links, chain redirects, use open redirects on trusted sites, host on well-known cloud services or swap look-alike characters. They can pad a URL with benign-looking words to shift a lexical score. Testing should include such edits on held-out URLs and report how recall changes. A model should sit beside blocklists, sender checks and browser isolation.

Public reporting feeds accept outside input, so planted labels are possible. Teams should audit label sources.

### 6.2 Concept drift

URL patterns change as attackers, hosting services and benign sites change. Gama et al. (2014) review methods for adapting to such drift. Our protocol should report metrics for each month of the test period, so decay is visible. In production, monitor score distributions and sampled labels, and retrain on a stated schedule or trigger. Labels often arrive late.

### 6.3 Privacy

URLs can carry email addresses, session tokens, password reset codes, search terms and document names. Collection should keep only what the task needs. Strip or hash sensitive parts, limit access and set a retention period. Stripping changes the input, so training and serving must apply the same rule. Sending browsing history to a remote scorer exposes user behaviour, so local scoring is preferable where the model is small enough. Fetching a private link can cause harm, and the crawler needs rules that forbid it.

### 6.4 Limits of this paper

We propose a protocol and have not run it. We make no claim that one model family beats another. The review is selective and does not follow a systematic search method.

## 7 Conclusion

Blocklists remain useful, but they block only what is listed. A learned classifier can score a new URL from its text. When the cost is justified, it can add host and page facts. Its value depends on an honest test. We recommend time-ordered splits, a stated class ratio, precision and recall at a cost-based threshold, and results by month. A simple baseline should stand next to every deep model. The next step is to run this protocol and publish the code, splits and failures.

## References

Axelsson, S. (2000). The base-rate fallacy and the difficulty of intrusion detection. ACM Transactions on Information and System Security.

Breiman, L. (2001). Random forests. Machine Learning.

Canali, D., Cova, M., Vigna, G. and Kruegel, C. (2011). Prophiler: a fast filter for the large-scale detection of malicious web pages. WWW.

Chen, T. and Guestrin, C. (2016). XGBoost: A scalable tree boosting system. KDD.

Devlin, J., Chang, M.-W., Lee, K. and Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL.

Friedman, J. H. (2001). Greedy function approximation: a gradient boosting machine. Annals of Statistics.

Gama, J., Žliobaitė, I., Bifet, A., Pechenizkiy, M. and Bouchachia, A. (2014). A survey on concept drift adaptation. ACM Computing Surveys.

Le, H., Pham, Q., Sahoo, D. and Hoi, S. C. H. (2018). URLNet: Learning a URL representation with deep learning for malicious URL detection. arXiv:1802.03162.

Le Pochat, V., Van Goethem, T., Tajalizadehkhoob, S., Korczyński, M. and Joosen, W. (2019). Tranco: A research-oriented top sites ranking hardened against manipulation. NDSS.

Ma, J., Saul, L. K., Savage, S. and Voelker, G. M. (2009a). Beyond blacklists: learning to detect malicious web sites from suspicious URLs. KDD.

Ma, J., Saul, L. K., Savage, S. and Voelker, G. M. (2009b). Identifying suspicious URLs: an application of large-scale online learning. ICML.

Mamun, M. S. I., Rathore, M. A., Lashkari, A. H., Stakhanova, N. and Ghorbani, A. A. (2016). Detecting malicious URLs using lexical analysis. Network and System Security (NSS).

Pendlebury, F., Pierazzi, F., Jordaney, R., Kinder, J. and Cavallaro, L. (2019). TESSERACT: Eliminating experimental bias in malware classification across space and time. USENIX Security.

PhishTank. https://phishtank.org

Sahoo, D., Liu, C. and Hoi, S. C. H. (2017). Malicious URL detection using machine learning: A survey. arXiv:1701.07179.

Saito, T. and Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. PLOS ONE.

Sheng, S., Wardman, B., Warner, G., Cranor, L. F., Hong, J. and Zhang, C. (2009). An empirical analysis of phishing blacklists. CEAS.

Thomas, K., Grier, C., Ma, J., Paxson, V. and Song, D. (2011). Design and evaluation of a real-time URL spam filtering service. IEEE Symposium on Security and Privacy.

URLhaus, abuse.ch. https://urlhaus.abuse.ch

Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł. and Polosukhin, I. (2017). Attention is all you need. NeurIPS.
