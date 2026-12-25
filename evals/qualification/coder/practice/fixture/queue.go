package reminders

type Desk struct {
	ID      string
	Elapsed int
}

func (p Plan) Due(desks []Desk) []string {
	var due []string
	for _, desk := range desks {
		if desk.Elapsed >= p.interval(desk.ID) {
			due = append(due, desk.ID)
		}
	}
	return due
}
