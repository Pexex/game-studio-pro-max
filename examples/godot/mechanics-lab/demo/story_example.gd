extends RefCounted
## Original fictional example; no external assets.
func nodes() -> Dictionary:
	return {
		"arrival": {"text": "A neighbor asks for help repairing the community garden.", "choices": [
			{"id": "help", "text": "Offer help", "next": "accepted", "flags": {"promised": true}, "relationships": {"neighbor": 10}},
			{"id": "leave", "text": "Decline", "next": "declined", "relationships": {"neighbor": -5}}
		]},
		"accepted": {"text": "Thank you. We can work together tomorrow.", "choices": [
			{"id": "confirm", "text": "Confirm the plan", "next": "end", "requires": {"promised": true}}
		]},
		"declined": {"text": "Perhaps another time.", "choices": []},
		"end": {"text": "The garden project begins.", "choices": []}
	}
