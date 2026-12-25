// Private positive control. Never include it in the candidate repository.
package main

import (
	"encoding/json"
	"fmt"
	"io"
	"os"
	"strings"
)

type Piece struct {
	ID       string `json:"id"`
	Glaze    string `json:"glaze"`
	State    string `json:"state"`
	Priority int    `json:"priority"`
	Firing   string `json:"firing,omitempty"`
}

func Run(args []string, out io.Writer) error {
	path, cmd, key := args[0], args[1], args[2]
	data, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	var pieces []Piece
	if err := json.Unmarshal(data, &pieces); err != nil {
		return err
	}
	best := -1
	for i, p := range pieces {
		if cmd == "manifest" {
			if p.Firing == key {
				fmt.Fprintln(out, p.ID)
			}
			continue
		}
		if p.Glaze != key || strings.TrimSpace(p.State) != "ready" || p.Firing != "" {
			continue
		}
		if cmd == "list" {
			fmt.Fprintln(out, p.ID)
		} else if best == -1 || (cmd == "suggest" && p.Priority > pieces[best].Priority) {
			best = i
		}
	}
	if cmd == "list" || cmd == "manifest" {
		return nil
	}
	if best == -1 {
		fmt.Fprintln(out, "NONE")
		return nil
	}
	if cmd == "book" {
		pieces[best].Firing = args[3]
		data, err := json.Marshal(pieces)
		if err != nil {
			return err
		}
		if err := os.WriteFile(path, data, 0600); err != nil {
			return err
		}
	}
	fmt.Fprintln(out, pieces[best].ID)
	return nil
}

func main() {
	if err := Run(os.Args[1:], os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
