package main

import (
	"encoding/json"
	"fmt"
	"io"
	"os"
)

type Piece struct {
	ID       string `json:"id"`
	Glaze    string `json:"glaze"`
	State    string `json:"state"`
	Priority int    `json:"priority"`
}

func Run(args []string, out io.Writer) error {
	if len(args) != 3 || args[1] != "list" {
		return fmt.Errorf("usage: kiln FILE list GLAZE")
	}
	data, err := os.ReadFile(args[0])
	if err != nil {
		return err
	}
	var pieces []Piece
	if err := json.Unmarshal(data, &pieces); err != nil {
		return err
	}
	for _, p := range pieces {
		if p.Glaze == args[2] && p.State != "fired" {
			fmt.Fprintln(out, p.ID)
		}
	}
	return nil
}

func main() {
	if err := Run(os.Args[1:], os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
