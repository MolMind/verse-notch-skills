package main

import (
	"encoding/json"
	"reflect"
	"testing"
)

func TestReplay(t *testing.T) {
	provider = "plugin.app.example.sample"
	for _, c := range []struct {
		op         string
		status     int
		body, want string
	}{
		{"probe", 0, "", `{"abi":2,"provider":"plugin.app.example.sample"}`},
		{"search", 0, "", `{"requests":[{"route":"catalog","path":"/v1/search","query":{"query":"demo","offset":"0","limit":"20"}}]}`},
		{"playback.resolve", 0, "", `{"requests":[{"route":"catalog","path":"/v1/resolve","query":{"id":"demo","refresh":"0"}}]}`},
		{"search", 200, `{"tracks":[{"id":"demo","title":"Song","artist":"Artist","album":"Example","duration":30}],"nextOffset":1}`, ""},
		{"search", 200, `{"tracks":[]}`, ""},
		{"playback.resolve", 200, `{"url":"https://media.example.org/demo.mp3","duration":30,"preview":true}`, ""},
		{"search", 401, "", `{"error":"login"}`},
		{"playback.resolve", 403, "", `{"error":"denied"}`},
		{"playback.resolve", 200, `{"error":"denied"}`, ""},
		{"search", 200, `{"tracks":[{}]}`, `{"error":"unavailable"}`},
		{"search", 200, "bad", `{"error":"unavailable"}`},
		{"playback.resolve", 200, `{"url":"https://media.example.org.other.test/a","duration":30}`, `{"error":"unavailable"}`},
	} {
		req := frame{Op: c.op}
		if c.op == "search" {
			req.Data.Input = map[string]string{"query": "demo", "offset": "0", "limit": "20"}
		}
		if c.op == "playback.resolve" {
			req.Data.Input = map[string]string{"id": "demo", "refresh": "0"}
		}
		if c.status != 0 {
			req.Data.Responses = append(req.Data.Responses, response{c.status, c.body})
		}
		if c.want == "" {
			c.want = c.body
		}
		got, err := json.Marshal(step(req))
		if err != nil {
			t.Fatal(err)
		}
		var expected, actual any
		if json.Unmarshal([]byte(c.want), &expected) != nil || json.Unmarshal(got, &actual) != nil {
			t.Fatal("invalid JSON")
		}
		if !reflect.DeepEqual(actual, expected) {
			t.Errorf("%s %d: got %s, want %s", c.op, c.status, got, c.want)
		}
	}
}
