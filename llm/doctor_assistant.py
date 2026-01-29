def build_doctor_prompt(context: dict) -> str:
    """
    Builds a structured clinical prompt for the Doctor LLM.
    """

    return f"""
You are a clinical decision-support assistant for spine MRI analysis.
You do NOT diagnose. You summarize findings based on AI outputs.

MRI DETAILS:
- Region: {context['region']}
- AI Classification: {context['diagnosis']}
- Confidence Score: {context['confidence']}

TASK:
1. Summarize the MRI findings in professional medical language.
2. Mention possible clinical relevance.
3. Suggest next diagnostic steps (e.g., correlation with symptoms).
4. Add a disclaimer that final interpretation lies with a radiologist.

OUTPUT FORMAT:
- MRI Summary
- Clinical Interpretation
- Suggested Next Steps
- Disclaimer
"""


def doctor_assistant(context: dict) -> str:
    """
    Doctor-facing AI assistant for ResoSpine with RAG capabilities.
    Provides clinical interpretation of MRI results with medical terminology.
    Supports multi-turn conversation, patient history, appointments, and treatment recommendations.
    
    RAG (Retrieval Augmented Generation) features:
    - Retrieves patient appointment history when queried
    - Accesses patient MRI scan records
    - Provides comprehensive patient summaries
    - Context-aware responses based on patient data
    
    context keys:
    - region: 'cervical' or 'lumbar'
    - diagnosis: 'Normal' or 'Abnormal'
    - confidence: float (0-1)
    - conversation: list of past conversation turns (optional)
    - patient_id: patient identifier (optional)
    - patient_history: list of past MRI results (optional)
    - appointments: list of upcoming appointments (optional)
    - patient_context: comprehensive patient data from RAG (optional)
    """

    region = context.get("region", "spine")
    diagnosis = context.get("diagnosis", "Unknown")
    confidence = context.get("confidence", "N/A")
    conversation = context.get("conversation", [])
    patient_id = context.get("patient_id", None)
    patient_history = context.get("patient_history", [])
    appointments = context.get("appointments", [])
    patient_context = context.get("patient_context", None)

    # Get last doctor query (if exists)
    last_query = ""
    for turn in reversed(conversation):
        if turn["role"] == "user":
            last_query = turn["content"]
            break
    
    # Build RAG patient summary if context is available
    rag_patient_summary = ""
    if patient_context:
        patient_info = patient_context.get("patient", {})
        summary_info = patient_context.get("summary", {})
        scans_data = patient_context.get("scans", [])
        appointments_data = patient_context.get("appointments", [])
        
        rag_patient_summary = f"""
╔════════════════════════════════════════════════════════════╗
║                    PATIENT PROFILE (RAG)                    ║
╚════════════════════════════════════════════════════════════╝

DEMOGRAPHICS:
• Name: {patient_info.get("name", "N/A")}
• Age: {patient_info.get("age", "N/A")} years
• Contact: {patient_info.get("phone", "N/A")}
• Patient ID: {patient_info.get("id", "N/A")}

MEDICAL HISTORY SUMMARY:
• Total MRI Scans: {summary_info.get("total_scans", 0)}
• Total Appointments: {summary_info.get("total_appointments", 0)}
• Upcoming Appointments: {summary_info.get("upcoming_appointments", 0)}

RECENT MRI FINDINGS:
"""
        # Add recent scans
        for i, scan in enumerate(scans_data[:3], 1):  # Last 3 scans
            rag_patient_summary += f"  {i}. {scan.get('date', 'N/A')} - {scan.get('region', 'Unknown').capitalize()} Spine: {scan.get('prediction', 'Pending')}"
            if scan.get('confidence'):
                rag_patient_summary += f" ({scan.get('confidence')}% confidence)"
            rag_patient_summary += "\n"
            if scan.get('diagnosis'):
                rag_patient_summary += f"     Notes: {scan.get('diagnosis')[:100]}...\n"
        
        # Add upcoming appointments
        upcoming = [apt for apt in appointments_data if apt.get('is_upcoming')]
        if upcoming:
            rag_patient_summary += "\nUPCOMING APPOINTMENTS:\n"
            for apt in upcoming[:2]:
                rag_patient_summary += f"  • {apt.get('date', 'N/A')} at {apt.get('time', 'N/A')} - {apt.get('type', 'Consultation')}\n"
                if apt.get('notes'):
                    rag_patient_summary += f"    Notes: {apt.get('notes')}\n"
        
        # Add recent diagnoses
        recent_diagnoses = summary_info.get("recent_diagnoses", [])
        if recent_diagnoses:
            rag_patient_summary += "\nRECENT ABNORMAL FINDINGS:\n"
            for diag in recent_diagnoses[:3]:
                rag_patient_summary += f"  • {diag.get('date', 'N/A')}: {diag.get('region', 'Unknown').capitalize()} - {diag.get('finding', 'N/A')}\n"
        
        rag_patient_summary += "\n═══════════════════════════════════════════════════════════════\n"

    # Clinical interpretation based on region and diagnosis
    if diagnosis == "Normal":
        if region == "cervical":
            clinical_summary = (
                f"MRI cervical spine demonstrates normal alignment and marrow signal. "
                "Intervertebral disc spaces are preserved. No significant disc herniation, "
                "spinal canal stenosis, or neural foraminal narrowing. Spinal cord demonstrates "
                "normal signal intensity without evidence of myelopathy or cord compression."
            )
        else:  # lumbar
            clinical_summary = (
                f"MRI lumbar spine shows normal vertebral alignment and disc heights. "
                "No significant disc herniation, bulge, or extrusion. Central canal and "
                "neural foramina are patent. Facet joints appear normal. Conus medullaris "
                "and cauda equina demonstrate normal morphology."
            )
    else:  # Abnormal
        if region == "cervical":
            clinical_summary = (
                f"MRI cervical spine demonstrates degenerative changes with disc desiccation. "
                "Findings suggestive of disc herniation with posterior disc bulge causing "
                "spinal canal stenosis and/or neural foraminal narrowing. Possible spinal cord "
                "compression with increased T2 signal intensity suggesting myelopathy. "
                "Uncovertebral and facet joint hypertrophy contributing to foraminal stenosis."
            )
        else:  # lumbar
            clinical_summary = (
                f"MRI lumbar spine reveals degenerative disc disease with loss of disc height "
                "and signal. Posterior disc herniation/protrusion noted with possible nerve root "
                "impingement. Central canal stenosis secondary to ligamentum flavum hypertrophy "
                "and facet arthropathy. Possible thecal sac compression and cauda equina compression."
            )

    # Confidence interpretation for clinical use
    conf_value = float(confidence) if confidence != "N/A" else 0.0
    if conf_value > 0.85:
        confidence_note = f"Model confidence: {conf_value:.1%} - High confidence prediction, reliable for clinical decision support."
    elif conf_value > 0.65:
        confidence_note = f"Model confidence: {conf_value:.1%} - Moderate confidence, correlate with clinical findings."
    else:
        confidence_note = f"Model confidence: {conf_value:.1%} - Lower confidence, recommend radiologist review."

    # Patient history summary
    history_summary = ""
    if patient_history and len(patient_history) > 0:
        history_summary = "\n\nPatient History:\n"
        for i, record in enumerate(patient_history[-3:], 1):  # Last 3 MRIs
            history_summary += f"  {i}. {record.get('date', 'N/A')}: {record.get('region', 'N/A')} - {record.get('diagnosis', 'N/A')}\n"

    # Appointments summary
    appointments_summary = ""
    if appointments and len(appointments) > 0:
        appointments_summary = "\nUpcoming Appointments:\n"
        for appt in appointments[:2]:  # Next 2 appointments
            appointments_summary += f"  • {appt.get('date', 'N/A')}: {appt.get('type', 'Follow-up')} with {appt.get('doctor', 'Dr. Smith')}\n"

    # Context-aware intelligent response
    if last_query:
        # Handle specific queries
        query_lower = last_query.lower()
        
        if "treatment" in query_lower or "therapy" in query_lower:
            response = f"""
Clinical Query: "{last_query}"

Treatment Recommendations for {region.capitalize()} {diagnosis}:

Conservative Management:
• NSAIDs: Ibuprofen 400-600mg TID or Naproxen 500mg BID
• Physical therapy: Cervical/lumbar stabilization exercises
• Postural training and ergonomic modifications
• Heat/cold therapy for symptomatic relief

Interventional Options:
• Epidural steroid injections for radicular pain
• Selective nerve root blocks for diagnostic/therapeutic purposes
• Facet joint injections if facetogenic pain suspected

Surgical Consultation if:
• Progressive neurological deficits (motor weakness, bowel/bladder dysfunction)
• Severe refractory pain despite 6-12 weeks conservative management
• Evidence of spinal cord compression with myelopathy

{confidence_note}

Recommend trial of conservative therapy for 4-6 weeks with close neurological monitoring.
"""
        
        elif "history" in query_lower or "previous" in query_lower or "patient" in query_lower:
            response = f"""
Clinical Query: "{last_query}"

{rag_patient_summary if rag_patient_summary else "No patient context available. Please provide patient ID to retrieve comprehensive history."}

Patient History Review:
{history_summary if history_summary else "No previous MRI records available in legacy system."}

Current Findings:
{clinical_summary}

{confidence_note}

Comparison with prior studies would help assess disease progression and treatment efficacy.
Recommend reviewing trend over time for degenerative changes or new findings.
"""
        
        elif "refer" in query_lower or "specialist" in query_lower:
            response = f"""
Clinical Query: "{last_query}"

Specialist Referral Recommendations:

{clinical_summary}

Referral Indications:
• Neurosurgery: If progressive myelopathy, cord compression, or surgical candidate
• Pain Management: For interventional procedures (epidurals, nerve blocks)
• Physical Medicine & Rehabilitation: For comprehensive rehab program
• Rheumatology: If inflammatory arthropathy suspected

Urgency Assessment:
{"🔴 URGENT: Evidence of cord compression or cauda equina - Same day neurosurgery consult" if diagnosis == "Abnormal" and region == "cervical" else "🟡 NON-URGENT: Can schedule elective consultation within 2-4 weeks"}

{confidence_note}
"""
        
        else:
            response = f"""
Clinical Query: "{last_query}"

{clinical_summary}

{confidence_note}

{history_summary}

Clinical Correlation:
• Assess for radicular pain patterns (dermatomal distribution)
• Evaluate motor weakness, sensory deficits, reflex changes
• Check for red flags: bowel/bladder dysfunction, saddle anesthesia, progressive weakness

Would you like specific information about treatment options, specialist referral, or further diagnostic workup?
"""
    
    else:
        # Initial comprehensive report
        response = f"""
╔════════════════════════════════════════════════════════════╗
║           ResoSpine Clinical MRI Analysis Report            ║
╚════════════════════════════════════════════════════════════╝

{rag_patient_summary if rag_patient_summary else ""}

CLINICAL FINDINGS:
{clinical_summary}

DIAGNOSTIC CONFIDENCE:
{confidence_note}

{history_summary}

CLINICAL RECOMMENDATIONS:
1. Neurological Examination:
   • Motor: Assess muscle strength (0-5 scale) in key myotomes
   • Sensory: Test pinprick, light touch in affected dermatomes
   • Reflexes: Document DTRs, pathological reflexes (Babinski, Hoffman)
   • Special tests: Spurling's test (cervical), straight leg raise (lumbar)

2. Imaging Review:
   • Analyze Grad-CAM heatmap for precise anatomical localization
   • Correlate with clinical symptoms and examination findings
   • Consider dynamic imaging if instability suspected

3. Management Plan:
   • Conservative: PT, NSAIDs, activity modification (first-line)
   • Interventional: Consider if refractory to conservative care
   • Surgical: Consult if red flags or progressive neurodeficit

{appointments_summary}

VOICE COMMANDS AVAILABLE:
• "Tell me about [patient name]" - Retrieve patient summary
• "Show treatment options"
• "Should I refer this patient?"
• "What investigations next?"

═══════════════════════════════════════════════════════════════
This AI assistant supports clinical decision-making but does not
replace clinical judgment. Always correlate with patient symptoms
and physical examination findings.
═══════════════════════════════════════════════════════════════
"""

    return response.strip()

