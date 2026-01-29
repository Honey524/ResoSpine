def patient_assistant(context: dict) -> str:
    """
    Patient-facing AI assistant.
    Explains MRI results in simple, empathetic language.
    Supports multi-turn conversation.
    
    context keys:
    - region
    - diagnosis
    - confidence
    - conversation (optional list of past turns)
    """

    region = context.get("region", "spine")
    diagnosis = context.get("diagnosis", "Unknown")
    confidence = context.get("confidence", "N/A")
    conversation = context.get("conversation", [])

    # Get last patient question (if exists)
    last_question = ""
    for turn in reversed(conversation):
        if turn["role"] == "user":
            last_question = turn["content"]
            break

    # Base explanation
    if diagnosis == "Normal":
        base_explanation = (
            f"Your MRI scan of the {region} spine does not show any major problems. "
            "This usually means your spine structure looks healthy."
        )
    else:
        base_explanation = (
            f"Your MRI scan of the {region} spine shows some changes. "
            "These changes are common and can be related to wear and tear, posture, or stress on the spine."
        )

    # Confidence explanation (kept simple)
    confidence_text = (
        f"The system is fairly confident about this result (confidence score: {confidence})."
        if confidence != "N/A"
        else ""
    )

    # Context-aware response
    if last_question:
        response = f"""
I understand your question: "{last_question}"

{base_explanation}

{confidence_text}

This does NOT automatically mean something serious.
Many people with similar MRI findings live normal lives with proper care.

What usually helps:
• Consulting a doctor for proper interpretation  
• Physiotherapy or exercises (if advised)  
• Maintaining good posture and activity  

If you want, you can ask me:
• What this condition means in daily life  
• Whether it can get worse  
• What doctors usually recommend next  
"""
    else:
        response = f"""
Here is a simple explanation of your MRI result:

{base_explanation}

{confidence_text}

Remember:
• MRI results are just one part of diagnosis  
• Your doctor will consider symptoms and physical examination  
• This assistant is here to help you understand, not replace medical advice  

You can ask me anything you are worried about.
"""

    # Mandatory medical safety disclaimer
    response += """

Important note:
I am an AI assistant designed to help explain medical information.
I cannot diagnose or replace a doctor.
Please discuss your MRI results with a qualified healthcare professional.
"""

    return response.strip()
