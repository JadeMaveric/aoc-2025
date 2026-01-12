package main

import (
	"bufio"
	"fmt"
	"io"
	"log"
	"os"
)

const dialSize = 100

func abs(n int) int {
	if n < 0 {
		return -n
	}
	return n
}

func parseLine(line string) int {
	sign := 1
	if line[0] == 'L' {
		sign = -1
	}

	n := 0
	for i := 1; i < len(line); i++ {
		n = n*10 + int(line[i]-'0')
	}

	return sign * n
}

func rotate(cursor int, delta int) (newCursor int, passes int) {
	// Normalize the delta and count full rotations
	if abs(delta) > dialSize {
		passes = abs(delta) / dialSize
		delta = delta % dialSize
	}

	newCursor = cursor + delta

	// Check if we passed zero after applying the delta
	// Ignore if we're already on zero - we already count it with part 1
	if (cursor != 0) && (newCursor < 0 || newCursor > dialSize) {
		passes += 1
	}

	newCursor %= dialSize
	if newCursor < 0 {
		newCursor += dialSize
	}

	return newCursor, passes
}

func solve(r io.Reader) (int, int, error) {
	scanner := bufio.NewScanner(r)

	zeroHits := 0
	zeroPasses := 0
	cursor := 50

	for scanner.Scan() {
		delta := parseLine(scanner.Text())
		var passes int
		cursor, passes = rotate(cursor, delta)

		if cursor == 0 {
			zeroHits += 1
		}
		zeroPasses += passes

		// fmt.Println(delta, "\t", cursor, "\t", hits, "\t", fullHits)
	}

	zeroPasses += zeroHits

	return zeroHits, zeroPasses, scanner.Err()
}

func main() {
	file, err := os.Open("test-1.txt")
	if err != nil {
		log.Fatal(err)
	}
	defer file.Close()

	ans1, ans2, err := solve(file)
	if err != nil {
		log.Fatal(err)
	}

	fmt.Println("Answer 1:", ans1)
	fmt.Println("Answer 2:", ans2)
}
