import json
from sqlalchemy.orm import Session
from app.models import Question

SAMPLE = [
 dict(chapter="Mechanics", topic="Kinematics", level="higher_secondary", difficulty="easy", kind="mcq",
      prompt="A body starts from rest and accelerates uniformly at 2 m/s² for 5 s. Its final speed is:",
      options=["5 m/s","10 m/s","12 m/s","20 m/s"], answer="10 m/s",
      explanation="Use v = u + at = 0 + 2×5 = 10 m/s.", marks=1, negative_marks=.25),
 dict(chapter="Mechanics", topic="Work and Energy", level="school", difficulty="medium", kind="mcq",
      prompt="The SI unit of work is:", options=["Watt","Newton","Joule","Pascal"], answer="Joule",
      explanation="Work = force × displacement; its SI unit is the joule.", marks=1, negative_marks=.25),
 dict(chapter="Electricity", topic="Ohm's Law", level="school", difficulty="easy", kind="mcq",
      prompt="A 6 Ω resistor carries 2 A. The potential difference is:",
      options=["3 V","8 V","12 V","18 V"], answer="12 V",
      explanation="V = IR = 2 × 6 = 12 V.", marks=1, negative_marks=.25),
 dict(chapter="Waves", topic="Wave speed", level="undergraduate", difficulty="medium", kind="numerical",
      prompt="A wave has frequency 50 Hz and wavelength 2 m. Find its speed (m/s).",
      options=[], answer="100", explanation="v = fλ = 50 × 2 = 100 m/s.", marks=2, negative_marks=0),
 dict(chapter="Thermodynamics", topic="First law", level="postgraduate", difficulty="medium", kind="mcq",
      prompt="For a system using ΔU = Q − W, W represents:",
      options=["Work done on the system","Work done by the system","Heat supplied","Change in entropy"],
      answer="Work done by the system", explanation="This is the common physics sign convention.", marks=1, negative_marks=.25),
]
def seed_questions(db: Session):
    if db.query(Question).count() == 0:
        for item in SAMPLE:
            options = item.pop("options")
            db.add(Question(**item, options_json=json.dumps(options), status="published"))
        db.commit()
