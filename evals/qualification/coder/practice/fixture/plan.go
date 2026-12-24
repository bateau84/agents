package reminders

type Plan struct {
	Default   int
	Overrides map[string]int
	Retry     int
}

func orDefault(value, fallback int) int {
	if value == 0 {
		return fallback
	}
	return value
}

func (p Plan) RetryMinutes() int {
	return orDefault(p.Retry, 5)
}

func (p Plan) interval(desk string) int {
	return orDefault(p.Overrides[desk], p.Default)
}

func (p Plan) Preview(desk string) int {
	return p.interval(desk)
}
