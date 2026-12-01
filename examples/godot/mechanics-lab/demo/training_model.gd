extends RefCounted
## Local training rules; separate input and display from simulation.
const Health = preload("res://components/health.gd")
const Stamina = preload("res://components/stamina.gd")
const Cooldown = preload("res://components/cooldown.gd")
const Charge = preload("res://components/charge.gd")
const RoundScore = preload("res://components/round_score.gd")

const ATTACK_COST: int = 25
const MIN_DAMAGE: int = 20
const MAX_DAMAGE: int = 60
const RECOVERY_PERIOD: int = 6

var health = Health.new(100)
var stamina = Stamina.new(100, 100)
var cooldown = Cooldown.new(30)
var charge = Charge.new(60)
var score = RoundScore.new(3)
var tick: int = 0
var event_id: int = 0
var message: String = "Hold Space to charge, release to attack."

func advance() -> void:
	if score.finished():
		return
	tick += 1
	charge.advance()
	if tick % RECOVERY_PERIOD == 0:
		stamina.recover(1)

func begin_charge() -> bool:
	if score.finished() or not cooldown.ready(tick) or not stamina.can_spend(ATTACK_COST):
		message = "Wait for cooldown or stamina."
		return false
	return charge.begin()

func cancel_charge() -> void:
	charge.cancel()

func release_attack() -> bool:
	var charged: int = charge.release()
	if charged < 0 or score.finished() or not cooldown.ready(tick) or not stamina.can_spend(ATTACK_COST):
		return false
	# Single synchronous owner: eligibility is checked before the transaction.
	cooldown.commit(tick)
	stamina.spend(ATTACK_COST)
	var amount := MIN_DAMAGE + floori(float(MAX_DAMAGE - MIN_DAMAGE) * charged / charge.limit)
	event_id += 1
	var applied: int = health.damage(amount, event_id)
	message = "Hit for %d HP." % applied
	if health.defeated():
		score.record(1, event_id)
		if score.finished():
			message = "Round complete! Press R to restart."
		else:
			health = Health.new(100)
			message = "Target defeated. Next target ready."
	return true
