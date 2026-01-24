package main

import "fmt"

type Stack[E any] struct {
	elements []E
}

func NewStack[E any]() Stack[E] {
	return Stack[E]{}
}

func (s *Stack[E]) Push(values ...E) {
	s.elements = append(s.elements, values...)
}

func (s *Stack[E]) Pop() (E, bool) {
	var v E

	if len(s.elements) > 0 {
		v = (s.elements)[len(s.elements)-1]
	}

	return v, len(s.elements) > 0
}

func (s *Stack[E]) Len() int {
	return len(s.elements)
}

func main() {
	s := NewStack[int]()
	fmt.Println(s.Pop())
	// 0 false
	s.Push(5, 6)
	fmt.Println(s.Len())
	// 2
	v, ok := s.Pop()
	fmt.Println(v)
	// 6
	fmt.Println(ok)
	// true
}
