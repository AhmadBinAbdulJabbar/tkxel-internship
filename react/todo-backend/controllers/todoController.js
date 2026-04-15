const Todo = require("../models/Todo");

// GET
const getTodos = async (req, res) => {
  const todos = await Todo.find().sort("order");
  res.status(200).json(todos);
};

// POST
const createTodo = async (req, res) => {
  const count = await Todo.countDocuments();
  const todo = await Todo.create({
    text: req.body.text,
    order: count + 1,
  });
  res.status(201).json(todo);
};

// PUT
const updateTodo = async (req, res) => {
  const todo = await Todo.findByIdAndUpdate(
    req.params.id,
    { text: req.body.text },
    { new: true },
  );
    if (!todo) return res.status(404).json({ message: "Todo not found" });
    res.status(200).json(todo);
};

// DELETE
const deleteTodo = async (req, res) => {
	const todo = await Todo.findByIdAndDelete(req.params.id);
	if (!todo) return res.status(404).json({ message: "Todo not found" });
	res.status(200).json({ message: "Deleted" });
}

// PATCH
const reorderTodos = async (req, res) => {
  const { id1, id2 } = req.body;
  const [todo1, todo2] = await Promise.all([
    Todo.findById(id1),
    Todo.findById(id2),
  ]);
  if (!todo1 || !todo2) return res.status(404).json({ message: "Todo not found" });

  [todo1.order, todo2.order] = [todo2.order, todo1.order];
  await Promise.all([todo1.save(), todo2.save()]);
  res.json({ message: "Reordered" });
};

module.exports = {
	getTodos,
	createTodo,
	updateTodo,
	deleteTodo,
	reorderTodos
};

