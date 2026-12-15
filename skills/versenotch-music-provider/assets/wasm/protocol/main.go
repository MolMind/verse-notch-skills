// Replay fixture. The mock catalog returns the host's final JSON shape.
package main

import (
	"encoding/json"
	"net/url"
	"os"
	"strconv"
	"strings"
	"unicode"
)

var provider string // injected by pack-provider-v3.py

type response struct {
	Status int
	Text   string
}

type frame struct {
	Op   string
	Data struct {
		Input     map[string]string
		Responses []response
	}
}

type track struct {
	ID       string  `json:"id"`
	Title    string  `json:"title"`
	Artist   string  `json:"artist"`
	Album    string  `json:"album,omitempty"`
	Duration float64 `json:"duration"`
}

func textOK(s string, max int) bool {
	return len(s) <= max && strings.TrimSpace(s) != "" && strings.IndexFunc(s, unicode.IsControl) == -1
}

func mediaOK(s string) bool {
	u, err := url.Parse(s)
	return err == nil && u.Scheme == "https" && u.Host == "media.example.org" &&
		u.User == nil && !strings.Contains(s, "#") && len(s) <= 8192
}

func step(req frame) any {
	failure := map[string]string{"error": "unavailable"}
	path := ""
	switch req.Op {
	case "probe":
		return map[string]any{"abi": 2, "provider": provider}
	case "search":
		path = "/v1/search"
	case "playback.resolve":
		path = "/v1/resolve"
	default:
		return failure
	}
	if len(req.Data.Responses) == 0 {
		call := map[string]any{"route": "catalog", "path": path, "query": req.Data.Input}
		return map[string]any{"requests": []any{call}}
	}
	response := req.Data.Responses[0]
	switch response.Status {
	case 401:
		return map[string]string{"error": "login"}
	case 403:
		return map[string]string{"error": "denied"}
	case 200:
	default:
		return failure
	}
	// Copy only protocol fields. Never relay arbitrary requests from a response.
	var reply struct {
		Error      string
		Tracks     []track
		NextOffset int
		URL        string
		Duration   float64
		Preview    bool
	}
	if json.Unmarshal([]byte(response.Text), &reply) != nil {
		return failure
	}
	switch reply.Error {
	case "login", "denied":
		return map[string]string{"error": reply.Error}
	case "":
	default:
		return failure
	}
	if req.Op == "search" {
		limit, err := strconv.Atoi(req.Data.Input["limit"])
		if err != nil || reply.Tracks == nil || len(reply.Tracks) > limit {
			return failure
		}
		seen := map[string]bool{}
		for _, t := range reply.Tracks {
			if !textOK(t.ID, 256) || strings.TrimSpace(t.ID) != t.ID || seen[t.ID] ||
				!textOK(t.Title, 512) || !textOK(t.Artist, 512) || (t.Album != "" && !textOK(t.Album, 512)) ||
				t.Duration <= 0 || t.Duration > 86400 {
				return failure
			}
			seen[t.ID] = true
		}
		result := map[string]any{"tracks": reply.Tracks}
		offset, _ := strconv.Atoi(req.Data.Input["offset"])
		if reply.NextOffset > offset && reply.NextOffset <= 1000000 {
			result["nextOffset"] = reply.NextOffset
		}
		return result
	}
	if mediaOK(reply.URL) && reply.Duration > 0 && reply.Duration <= 86400 {
		return map[string]any{"url": reply.URL, "duration": reply.Duration, "preview": reply.Preview}
	}
	return failure
}

func main() {
	var req frame
	if json.NewDecoder(os.Stdin).Decode(&req) != nil || json.NewEncoder(os.Stdout).Encode(step(req)) != nil {
		os.Exit(1)
	}
}
