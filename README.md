# 🏙️ SmartCivic AI
### Smart Public Complaint Management System

**Report public problems and help build a better city through AI-powered technology.**

## 📌 About the Project

SmartCivic AI is an AI-powered public complaint management system developed using Python and Streamlit. It provides a digital platform where citizens can submit public complaints, track their progress, and view complaint updates.

The system uses machine learning for automatic complaint category prediction and priority identification. Administrators can manage complaints, update statuses, and monitor public issues through an interactive analytics dashboard.

## 🎯 Project Objectives

- Provide a simple platform for citizens to submit public complaints.
- Automatically predict complaint categories using machine learning.
- Identify complaint priority levels.
- Enable administrators to manage and monitor complaints.
- Allow citizens to track complaint status transparently.
- Present complaint statistics through an analytics dashboard.

## 🚀 Key Features

1. **Public Complaint Submission** – Submit complaints with personal details, location, and description.
2. **AI Category Prediction** – Automatically classify complaints into relevant categories.
3. **Priority Prediction** – Identify complaints as High, Medium, or Low priority.
4. **Complaint ID Generation** – Generate unique complaint identifiers.
5. **Search and Filtering** – Search and filter complaints by relevant details.
6. **Admin Dashboard** – Provide administrators with complaint management facilities.
7. **Status Management** – Update complaint statuses to Pending, In Progress, or Resolved.
8. **Complaint Tracking** – Allow citizens to track complaints using their complaint IDs.
9. **Status History** – Maintain a record of complaint status changes.
10. **Civic Analytics Dashboard** – Display complaint statistics and visualizations.

## 🛠️ Technologies Used

- **Programming Language:** Python
- **Frontend and Application Framework:** Streamlit
- **Database:** SQLite
- **Data Processing:** Pandas
- **Machine Learning:** Scikit-learn
- **Visualization:** Streamlit charts and data visualization
- **Web Technologies:** HTML and CSS

## 📂 Project Structure

```text
SmartCivic-AI/
│
├── app.py
├── train_model.py
├── complaint_model.pkl
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/hemanthsaimondi/SmartCivic-AI.git
```

### 2. Navigate to the project directory

```bash
cd SmartCivic-AI
```

### 3. Create a virtual environment (recommended)

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

### 5. Install the required dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser using the local Streamlit address displayed in the terminal.


## 🏗️ System Architecture

The SmartCivic AI system follows a modular architecture that integrates the Streamlit interface, machine learning model, SQLite database, and complaint management modules.

```mermaid
flowchart TD
    A[Citizens and Administrators] --> B[Streamlit Application - app.py]
    B --> C[Complaint Submission]
    C --> D[Input Validation]
    D --> E[AI Category Prediction]
    D --> F[Priority Prediction]
    E --> G[SQLite Database]
    F --> G
    G --> H[Admin Dashboard]
    G --> I[Complaint Tracking]
    H --> J[Status Management]
    J --> G
    G --> K[Civic Analytics Dashboard]

    L[train_model.py] --> M[Machine Learning Model]
    M --> N[complaint_model.pkl]
    N --> E
```


## 👨‍💻 Application Modules

- Citizen Complaint Submission
- AI-Based Complaint Classification
- Complaint Priority Prediction
- Complaint Search and Filtering
- Civic Analytics Dashboard
- Administrator Login
- Complaint Status Management
- Public Complaint Tracking
- Complaint Status History

## 📊 Project Testing

The following application functionalities were tested:

- Complaint submission and input validation
- Complaint ID generation
- AI-based category prediction
- Priority identification
- Administrator login validation
- Complaint status updates
- Public complaint tracking
- Complaint status history
- Dashboard statistics and visualizations

## 🔮 Future Enhancements

- SMS and email notifications
- Interactive geographical complaint mapping
- Mobile application integration
- Multilingual complaint submission
- Advanced AI-based complaint analysis
- Real-time complaint update notifications

## 🏁 Conclusion

SmartCivic AI demonstrates how artificial intelligence and web technologies can support efficient public complaint management. By combining automated complaint classification, priority identification, centralized administration, transparent tracking, and civic analytics, the project aims to contribute to smarter and more responsive cities.

**Building smarter cities through technology! 🏙️**

## 📜 License

No open-source license has been specified for this project yet.
