from fastapi import APIRouter, HTTPException
router = APIRouter(tags=["Physics reference"])

FORMULAS = [
 {"id":"kinematics-v","name":"Final velocity","equation":"v = u + at","topic":"Mechanics","variables":"u: initial velocity, a: acceleration, t: time"},
 {"id":"kinematics-s","name":"Displacement","equation":"s = ut + ½at²","topic":"Mechanics","variables":"u: initial velocity, a: acceleration, t: time"},
 {"id":"newton-2","name":"Newton's second law","equation":"F = ma","topic":"Mechanics","variables":"F: force, m: mass, a: acceleration"},
 {"id":"ohm","name":"Ohm's law","equation":"V = IR","topic":"Electricity","variables":"V: voltage, I: current, R: resistance"},
 {"id":"power","name":"Electrical power","equation":"P = VI = I²R = V²/R","topic":"Electricity","variables":"P: power, V: voltage, I: current, R: resistance"},
 {"id":"wave","name":"Wave speed","equation":"v = fλ","topic":"Waves","variables":"v: speed, f: frequency, λ: wavelength"},
 {"id":"thermal","name":"Heat transfer","equation":"Q = mcΔT","topic":"Thermodynamics","variables":"Q: heat, m: mass, c: specific heat, ΔT: temperature change"},
 {"id":"lens","name":"Thin lens equation","equation":"1/f = 1/v − 1/u","topic":"Optics","variables":"f: focal length, u: object distance, v: image distance (Cartesian convention)"},
]
@router.get("/formulas")
def formulas(topic: str | None = None):
    return [f for f in FORMULAS if not topic or f["topic"].casefold() == topic.casefold()]

@router.post("/units/convert")
def convert(payload: dict):
    value = payload.get("value")
    source = payload.get("from_unit")
    target = payload.get("to_unit")
    conversions = {
      ("m","cm"):100, ("cm","m"):0.01, ("km","m"):1000, ("m","km"):0.001,
      ("kg","g"):1000, ("g","kg"):0.001, ("s","ms"):1000, ("ms","s"):0.001,
      ("J","eV"):6.241509074e18, ("eV","J"):1.602176634e-19,
      ("Pa","kPa"):0.001, ("kPa","Pa"):1000
    }
    if not isinstance(value, (int, float)):
        raise HTTPException(status_code=400, detail="value must be numeric")
    if source == target: factor = 1
    else: factor = conversions.get((source, target))
    if factor is None: raise HTTPException(status_code=400, detail="Unsupported conversion pair")
    return {"value": value, "from_unit": source, "to_unit": target, "result": value * factor}
