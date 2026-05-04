# Ad_Fraud_Detection_Tool
Python-based rule-driven fraud detection script that flags suspicious click activity using predefined rules. The project focuses on implementing and evaluating rule-based detection logic, analysing its effectiveness and limitations compared to more adaptive approaches.

Core Functionality

Processes clickstream or ad interaction data
Applies rule-based logic to detect anomalies (e.g. high click frequency, repeated IP activity, abnormal patterns)
Flags and outputs potentially fraudulent clicks for further review
Designed to be simple, interpretable, and easy to modify
Implementation Details
Written in Python
Modular structure for rule definition and evaluation
Rules can be adjusted or extended without retraining a model
Outputs clear indicators of suspicious behaviour for the end user
Detection Approach

The system uses a rule-based framework, meaning:

Fraud is identified using explicit conditions (thresholds, patterns)
No training data or model fitting is required
Results are fully explainable and reproducible

Example rule types:

Excessive clicks within a short time window
Repeated interactions from the same source
Unusual activity patterns compared to baseline behaviour


Future Improvements

Integration of machine learning models for adaptive detection
Development of a hybrid system combining rules + ML
Use of real-world datasets for improved validation
More advanced behavioural and pattern-based detection methods
