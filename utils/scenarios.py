"""
Clinical Scenarios Engine
Loads and manages clinical training scenarios for the MoPT POC.
Uses a curated set of paediatric/clinical scenarios inspired by MedMCQA.
"""

import random

# Curated clinical scenarios relevant to MoPT's focus areas
SCENARIOS = [
    {
        "id": 1,
        "subject": "Paediatrics",
        "difficulty": 1,
        "question": "A 6-month-old presents with high fever (39.5°C), irritability, and a bulging fontanelle. What is your FIRST priority action?",
        "options": [
            "A. Administer paracetamol and monitor",
            "B. Perform lumbar puncture immediately",
            "C. Secure IV access, take blood cultures, and start empirical IV antibiotics immediately",
            "D. Request urgent CT head scan before any treatment"
        ],
        "correct": "C",
        "explanation": "This presentation is consistent with bacterial meningitis. Immediate IV antibiotics after blood cultures are the priority. Do not delay treatment for imaging. Lumbar puncture may follow once the patient is stabilised.",
        "topic_tags": ["meningitis", "emergency", "paediatrics", "antibiotics"]
    },
    {
        "id": 2,
        "subject": "Paediatrics",
        "difficulty": 1,
        "question": "A 2-year-old is brought in with a 3-day history of diarrhoea and vomiting. The child has sunken eyes, dry mucous membranes, and reduced skin turgor. What is the degree of dehydration?",
        "options": [
            "A. Mild dehydration (< 5%)",
            "B. Moderate dehydration (5-10%)",
            "C. Severe dehydration (> 10%)",
            "D. No significant dehydration"
        ],
        "correct": "B",
        "explanation": "Sunken eyes, dry mucous membranes, and reduced skin turgor indicate moderate dehydration (5-10%). Severe dehydration would also show lethargy, inability to drink, and absent urine output. Oral rehydration therapy is first-line for moderate dehydration.",
        "topic_tags": ["dehydration", "gastroenteritis", "paediatrics", "assessment"]
    },
    {
        "id": 3,
        "subject": "Neonatology",
        "difficulty": 2,
        "question": "A premature neonate (28 weeks gestation) is born with respiratory distress. Grunting, nasal flaring, and intercostal recession are noted. What is the most likely diagnosis?",
        "options": [
            "A. Pneumonia",
            "B. Respiratory Distress Syndrome (RDS)",
            "C. Meconium Aspiration Syndrome",
            "D. Transient Tachypnoea of the Newborn"
        ],
        "correct": "B",
        "explanation": "RDS is the most common cause of respiratory distress in premature neonates due to surfactant deficiency. It typically presents with early-onset grunting, nasal flaring, and intercostal recession. Treatment involves surfactant replacement therapy and respiratory support.",
        "topic_tags": ["neonatology", "respiratory", "prematurity", "RDS"]
    },
    {
        "id": 4,
        "subject": "Emergency Medicine",
        "difficulty": 2,
        "question": "A 4-year-old presents with sudden onset stridor, drooling, and sitting in a tripod position. Temperature is 39.8°C. What should you NOT do?",
        "options": [
            "A. Call senior anaesthetist immediately",
            "B. Keep the child calm and with the parent",
            "C. Attempt to examine the throat with a tongue depressor",
            "D. Prepare for emergency airway management"
        ],
        "correct": "C",
        "explanation": "This presentation is classic acute epiglottitis. Examining the throat can trigger complete airway obstruction. The priority is to keep the child calm, call senior anaesthetics immediately, and prepare for emergency airway management in theatre.",
        "topic_tags": ["epiglottitis", "airway", "emergency", "paediatrics"]
    },
    {
        "id": 5,
        "subject": "Paediatrics",
        "difficulty": 1,
        "question": "A 10-year-old child has a seizure lasting 3 minutes. It stops spontaneously. This is the child's first seizure. What is your immediate next step?",
        "options": [
            "A. Administer IV lorazepam immediately",
            "B. Assess airway, breathing, circulation and place in recovery position",
            "C. Arrange urgent MRI brain",
            "D. Start long-term anticonvulsant therapy"
        ],
        "correct": "B",
        "explanation": "After a seizure stops, immediate priority is ABC assessment and recovery position. Anticonvulsants are not needed for a self-terminating first seizure. Investigations follow stabilisation. Long-term therapy is not initiated after a single seizure without further evaluation.",
        "topic_tags": ["seizure", "emergency", "paediatrics", "ABC"]
    },
    {
        "id": 6,
        "subject": "Neonatology",
        "difficulty": 3,
        "question": "A term neonate has an Apgar score of 4 at 1 minute and 6 at 5 minutes. What does this indicate?",
        "options": [
            "A. Normal newborn transition",
            "B. Mild depression requiring only warmth and stimulation",
            "C. Moderate depression requiring positive pressure ventilation",
            "D. Severe depression requiring full resuscitation"
        ],
        "correct": "C",
        "explanation": "An Apgar score of 4-6 at 1 minute indicates moderate depression. Positive pressure ventilation should be initiated. Scores of 7-10 are normal; 4-6 moderate; 0-3 severe. The 5-minute score of 6 still warrants continued support and close monitoring.",
        "topic_tags": ["apgar", "neonatology", "resuscitation", "assessment"]
    },
    {
        "id": 7,
        "subject": "Paediatrics",
        "difficulty": 2,
        "question": "A 7-year-old with known asthma presents with wheeze, use of accessory muscles, and oxygen saturation of 91% on air. Peak flow is 45% of predicted. How would you classify this attack?",
        "options": [
            "A. Mild acute asthma",
            "B. Moderate acute asthma",
            "C. Severe acute asthma",
            "D. Life-threatening asthma"
        ],
        "correct": "C",
        "explanation": "Severe acute asthma in children is defined by: SpO2 < 92%, peak flow 33-50% predicted, use of accessory muscles. This child meets the criteria. Immediate treatment includes high-flow oxygen, back-to-back salbutamol nebulisers, and oral prednisolone.",
        "topic_tags": ["asthma", "respiratory", "paediatrics", "severity assessment"]
    },
    {
        "id": 8,
        "subject": "Emergency Medicine",
        "difficulty": 3,
        "question": "A 3-year-old is found unresponsive at home. No breathing is detected. CPR is started. What is the correct compression to ventilation ratio for a single rescuer in paediatric CPR?",
        "options": [
            "A. 30:2",
            "B. 15:2",
            "C. 15:1",
            "D. 30:1"
        ],
        "correct": "A",
        "explanation": "For a single rescuer performing paediatric CPR, the ratio is 30:2 — the same as adult CPR. The 15:2 ratio applies when two healthcare professionals are performing CPR on a child. Always follow current Resuscitation Council UK guidelines.",
        "topic_tags": ["CPR", "resuscitation", "emergency", "paediatrics"]
    },
    {
        "id": 9,
        "subject": "Pharmacology",
        "difficulty": 2,
        "question": "A 5-year-old weighing 20kg requires IV paracetamol for post-operative pain. What is the correct dose?",
        "options": [
            "A. 200mg (10mg/kg)",
            "B. 300mg (15mg/kg)",
            "C. 400mg (20mg/kg)",
            "D. 500mg (25mg/kg)"
        ],
        "correct": "B",
        "explanation": "IV paracetamol dose for children is 15mg/kg. For a 20kg child: 15 x 20 = 300mg. Maximum single dose is 1g. Always calculate doses by weight in paediatrics to avoid under or overdosing. Maximum daily dose is 60mg/kg/day.",
        "topic_tags": ["pharmacology", "paediatrics", "dosing", "paracetamol"]
    },
    {
        "id": 10,
        "subject": "Neonatology",
        "difficulty": 3,
        "question": "A neonate born at 32 weeks develops episodes of apnoea. Blood glucose is normal, sepsis screen is negative. What is the most appropriate treatment?",
        "options": [
            "A. IV phenobarbitone",
            "B. Caffeine citrate",
            "C. IV lorazepam",
            "D. Nasal CPAP only"
        ],
        "correct": "B",
        "explanation": "Caffeine citrate is the first-line treatment for apnoea of prematurity. It stimulates the respiratory centre and reduces apnoeic episodes. Nasal CPAP may be used alongside but caffeine is the pharmacological treatment of choice. Anticonvulsants are not indicated here.",
        "topic_tags": ["neonatology", "apnoea", "prematurity", "caffeine"]
    }
]


def get_scenarios_by_difficulty(difficulty: int):
    """Return scenarios filtered by difficulty level."""
    return [s for s in SCENARIOS if s["difficulty"] == difficulty]


def get_random_scenario(difficulty: int = None, exclude_ids: list = None):
    """Get a random scenario, optionally filtered by difficulty."""
    pool = SCENARIOS.copy()
    if difficulty:
        pool = [s for s in pool if s["difficulty"] == difficulty]
    if exclude_ids:
        pool = [s for s in pool if s["id"] not in exclude_ids]
    if not pool:
        pool = SCENARIOS.copy()
    return random.choice(pool)


def get_all_subjects():
    """Return unique subjects."""
    return list(set(s["subject"] for s in SCENARIOS))