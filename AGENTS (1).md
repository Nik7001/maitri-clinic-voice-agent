# Voice Agent Project (Doctor clinic + Property)

## Goal
Hindi voice agent: do businesses, do alag configurations, ek hi code.
- Clinic (Aarya): appointment booking, follow-up, report status, feedback, review link.
- Property (Aarya, ABC Realty): buy/rent, residential/commercial, flat/plot, location, size, budget, site visit.

## Stack
- Python 3.11+, Pipecat
- Sarvam: STT (saaras), LLM (sarvam-105b), TTS (bulbul)
- Exotel phone calls; WhatsApp Business Calling baad mein
- SQLite (testing), Postgres (live)
- `agent.py` maujooda starter hai. Ise aage badhao, dobara mat likho.

## Structure
- `agent.py`: pipeline
- `businesses/clinic.py`, `businesses/property.py`: prompt, tools, data fields
- `db.py`: appointments, leads, call logs, do-not-call list
- `outbound.py`: follow-up calls
- `tests/`: booking aur lead logic ke tests

## Rules
- Code se pehle plan dikhao. Ek baar mein ek hi phase.
- API yaad se mat likho: Pipecat, Sarvam aur Exotel ki current docs dekho.
- Secrets sirf `.env` mein. Real patient data test mein use mat karo.
- Har phase ke baad tests chalao aur batao kya test nahi hua.

## Agent behaviour
- Shuruaat mein batao ki AI assistant hai.
- Ek baar mein ek sawaal, chhote vaakya.
- Medical salah nahi. Emergency mein 108 batao.
- Booking tabhi confirm karo jab database mein save ho jaye.
- Review link har patient ko offer ho, sirf khush logon ko nahi.
- "Call mat karo" bolne par number do-not-call list mein daalo.
- Outbound call sirf sehmati wale numbers par.

## Phases
1. `agent.py` chalao aur browser/phone par test karo.
2. Business config alag karo; property flow aur lead saving.
3. Outbound follow-up calls (do-not-call check ke saath).
4. Review link, staff ko summary, call transfer.
5. WhatsApp calling.
6. India region server par deploy, logs aur backup.

## Done kab maanein
- Do log ek hi slot book na kar sakein.
- Har call ki summary save ho.
- 20 test calls (shor, Hinglish, beech mein tokna) theek chalein.
