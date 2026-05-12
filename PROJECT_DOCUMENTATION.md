# Term project documentation

This document merges the full text from all Word assignment files in this workspace, converted to Markdown for reading and tooling. Nothing below is summarized or truncated.

**Sources (original files):**

- `Task Workflow for understanding.docx`
- `Final_Project.docx`
- `Submission_Required.docx`

---

## Table of contents

1. [Task workflow for understanding](#1-task-workflow-for-understanding)
2. [Final project — assignment specification](#2-final-project--assignment-specification)
3. [Submission required — product prototype (Streamlit)](#3-submission-required--product-prototype-streamlit)

---

## 1. Task workflow for understanding

**Task Workflow for understanding**

**Energy Efficiency Optimization using Hotel Booking Demand Prediction**

### 🎯 Objective

The primary objective of this assignment is to design a predictive and analytical system that integrates demand forecasting with energy consumption optimization in the hospitality sector.

Students are required to:

- Predict **hotel customer demand (occupancy levels)** using hotel booking data
- Predict **energy consumption (heating and cooling loads)** using an energy efficiency dataset
- Develop a **combined smart energy optimization framework** by linking both predictive models

This approach helps simulate how occupancy levels directly influence energy usage in hotels, enabling more efficient resource management.

### Step 1: Dataset Selection

Students must utilize two datasets:

**Dataset 1: Hotel Booking Dataset**

This dataset will be used to predict:

- Number of guests
- Hotel occupancy or booking demand

**Dataset 2: Energy Efficiency Dataset**

This dataset will be used to predict:

- Heating load
- Cooling load

### Step 2: Data Preprocessing

Both datasets must undergo standard preprocessing steps:

**✔ Missing Value Handling**

- Identify missing values using `df.isnull().sum()`
- Handle missing values through removal or appropriate imputation techniques

**✔ Encoding**

- Convert categorical variables into numerical form using encoding techniques (e.g., Label Encoding, One-Hot Encoding)

**✔ Feature Selection**

- Select only relevant and meaningful features for model training

**✔ Feature Scaling**

- Normalize or standardize features to ensure uniform data distribution

### Step 3: Exploratory Data Analysis (EDA)

Students are required to perform EDA to understand data patterns.

**Hotel Booking Dataset:**

- Monthly booking trends
- Distribution of number of guests

**Energy Efficiency Dataset:**

- Relationship between heating load and input features
- Cooling load trends and correlations

**Objective of EDA:**

- Identify hidden patterns
- Understand relationships between variables
- Support model selection and feature engineering

### Step 4: Model Training

**Model 1: Demand Prediction Model**

**Dataset:** Hotel Booking Dataset

**Input Features:**

- Month
- Number of guests
- Length of stay

**Output:**

- Occupancy / booking demand

**Recommended Models:**

- Linear Regression
- Random Forest Regressor

**Model 2: Energy Prediction Model**

**Dataset:** Energy Efficiency Dataset

**Input Features:**

- Surface area
- Wall area
- Roof area
- Building height

**Output:**

- Heating load
- Cooling load

**Recommended Model:**

- Linear Regression

### Step 5: Model Integration

Both models should not be merged directly. Instead, they must be logically linked through a **connecting variable**.

**Linking Variable:**

- **Occupancy level**

**Integration Concept:**

The final energy usage is adjusted based on predicted occupancy:

**Final Energy Consumption = Predicted Energy × Occupancy Level**

**Example:**

- High occupancy (e.g., 80%) → Higher energy consumption
- Low occupancy (e.g., 30%) → Lower energy consumption

### Step 6: Prediction Phase

The system workflow will be:

1. Model 1 predicts **future hotel occupancy**
2. Model 2 predicts **base energy consumption**
3. Both outputs are combined to compute:

**Adjusted energy consumption based on occupancy**

### Step 7: Product Prototype Development

Students should develop a simple working prototype using:

**Tools:**

- Python
- Jupyter Notebook or Streamlit

**System Features:**

- User input (e.g., month, number of guests)
- Predicted hotel occupancy
- Estimated energy consumption

### Step 8: Report Writing

The final report must include the following sections:

**1. Introduction**

- Overview of energy challenges in hotels
- Importance of predictive energy management

**2. Product Design**

- Description of datasets
- Target users (e.g., hotel managers)
- System requirements

**3. Product Development**

- Tools and technologies used
- Machine learning models applied
- Methodology and workflow

**4. Project Management**

- Project timeline
- Risks and limitations
- Potential marketing or real-world applications

### Final Submission Requirements

Students must submit:

- ✅ Python implementation code
- ✅ EDA visualizations (graphs)
- ✅ Trained machine learning models
- ✅ Final report (approximately 2000 words)
- ✅ Optional: Simple UI prototype

### Final Summary

In this assignment:

- First, hotel booking demand is predicted using machine learning models
- Then, energy consumption is estimated using building efficiency data
- Finally, both outputs are integrated to create a smart energy optimization system

This framework demonstrates how predictive analytics can support sustainable energy management in the hospitality industry.

---

## 2. Final project — assignment specification

**ASSIGNMENT TITLE**

**_Energy Efficiency Optimization using Hotel Booking Demand Prediction: Product Prototype and Technical Report_**

### Assignment introduction

As a data scientist at a data science start-up company, you are tasked to design and develop a bespoke data science product for a specific application domain as part of an individual R&D project. The end users of your data science product have no or very limited knowledge of data science technologies, but expect to install, deploy and use your data science product for their company or organisation in an easy and userfriendly style.

The design and development of the product and the management of the R&D project will be based the following assumptions:

- The data source MUST be from opensource datasets, such as the [UCI Machine Learning Repository](https://archive.ics.uci.edu/ml/index.php)
- The theme of data and the purpose of data science product are decided by your individual interest and study/professional background
- The data science product programming languages (etc. JavaScript, R, or Python etc.) and development platforms (e.g., GoogleColab, RStudio, D3.JS, Tableau, or Unity etc.) for the assignment are also decided by yourself.

### Assignment deliverables

#### 1. Project technical report

The report must be structured with Introduction and Conclusion sections plus three distinct sections with each section covering each particular topic as subsections mentioned below:

#### Product design section

**Critically discuss the design of your data science product, including:**

- Data source and theme selection and specification
- Application domain/end user's requirements analysis
- Product functional and non-functional requirements specifications
- Product software architecture design
- Product use case specifications

#### Product development section

**Critically discuss the development of your data science product, including:**

- The selection of appropriate software tools/platforms and hardware methodologies (e.g., Desktop, Web, Mobile/BYOD, VR/AR)
- Product development software engineering methodology (e.g., Waterfall, Agile/Rapid Prototyping) • System testing method
- User evaluation plan and methods

#### Project management section

**Critically discuss the project management of your data science product, including:**

- Time management with Gantt Chart (make for 3 months)
- Risk assessment on personal information protection and data security/governance
- Quality control on software development
- Basic Customer/User relationship management
- Basic Product marketing strategy

Word Limit for the assignment is **2000 words** a word count **MUST** be included on your report. Only Word or OpenDoc format report is acceptable for the submission and marking.

Your report may be subject to checks for originality, which can include use of an electronic plagiarism detection service. Where you are asked to submit an individual piece of software work, the work must be entirely your own

---

## 3. Submission required — product prototype (Streamlit)

**Product Prototype (Streamlit Application)**

Students must submit a complete implementation of their data science product developed using the Streamlit framework.

### Submission format

The prototype must be submitted as a compressed ZIP file containing all necessary project files.

### Required folder structure

```text
Project_Name.zip
├── app.py
├── requirements.txt
├── README.md
├── model/ (optional)
├── data/ (optional)
├── notebook/ (optional)
└── images/ (optional)
```

### File descriptions

- **app.py:**  
  The main application file used to run the Streamlit interface.

- **requirements.txt:**  
  A list of all required Python libraries to ensure reproducibility.

- **README.md:**  
  A document providing clear instructions on:
  - Project objective
  - Tools and technologies used
  - Installation steps
  - Execution command (e.g., streamlit run app.py)
  - Description of inputs and outputs

- **model/** (optional):  
  Serialized machine learning models (e.g., .pkl, .joblib)

- **data/** (optional):  
  Only include small or sample datasets (large datasets should not be uploaded)

### Optional submission (deployment link)

Students are encouraged to deploy their application using Streamlit Cloud or any suitable platform and provide a live application link.

This allows for easier accessibility and evaluation of the system without local setup.

---

## Live application (this implementation)

**Streamlit Community Cloud:** [https://hospitality-hvac-forecaster.streamlit.app/](https://hospitality-hvac-forecaster.streamlit.app/)

The same URL is recorded in `project_info.json` and `README.md`.
