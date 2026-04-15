// import { useState } from "react";


// function Todolist() {
//     const [editIndex, setEditIndex] = useState(-null;
//     const [tasks, setTasks] = useState([]); 
//     const [newTask, setNewTask] = useState("");

//     function handleInputChange(event){
//         setNewTask(event.target.value);
//     }

//     function addTask(){
//         if(newTask.trim() !== ""){
//             setTasks([...tasks, newTask]);
//             setNewTask("");
//         }
//     }

//     function updateValue() {
//         const updatedTasks = [...tasks]; // 1. Create a shallow copy
//         updatedTasks[editIndex] = newTask; // 2. Modify the copy
//         setTasks(updatedTasks);            // 3. Update state with the copy
//         setNewTask("");
//         setEditIndex(-1);
//     }

//     function deleteTask(index){
//         const updatedTasks = tasks.filter((_, i) => i !== index)
//         setTasks(updatedTasks); 
//     }


//     function editTask(index) {
//         setEditIndex(index);
//         setNewTask(tasks[index]);
//     }

//     function moveTaskDown(index){
//         if(index < tasks.length - 1)
//         {
//             const updatedTasks = [...tasks];
//             [updatedTasks[index], updatedTasks[index + 1]] = 
//             [updatedTasks[index + 1], updatedTasks[index]];
//             setTasks(updatedTasks);       
//         }
//     }

//     function moveTaskUp(index){
//         if (index > 0) {
//             const updatedTasks = [...tasks];
//             [updatedTasks[index], updatedTasks[index - 1]] = 
//             [updatedTasks[index - 1], updatedTasks[index]];
//             setTasks(updatedTasks);          
//         }

//     }


//     return (
//         <div className="to-do-list">
//             <h1>To-Do-List</h1>
//             <div><input type="text"
//                 placeholder="Enter a task..."
//                 value={newTask}
//                 onChange={handleInputChange}
//             />
//             <button className="add-button" onClick={editIndex > -1 ? updateValue : addTask}>
//                 {editIndex > -1 ? "Update Task" : "Add Task"}
//             </button>
//             </div>

//             <ol>
//                 {tasks.map((task, index) => 
//                     <li key={index}>
//                         <span className="text">{task}</span>
//                         <button className="edit-button" onClick={() => editTask(index)}>Edit</button>
//                         <button className="delete-button" onClick={() => deleteTask(index)}>Delete</button>
//                         <button className="move-button" onClick={() => moveTaskUp(index)}>👆</button>
//                         <button className="move-button" onClick={() => moveTaskDown(index)}>👇</button>
//                     </li>
//                 )}
//             </ol>
//         </div>
//     )
// }


// export default Todolist;


import { useState, useEffect } from "react";
import * as api from "./api";

function Todolist() {
  const [editId, setEditId]   = useState(null);   // now tracking _id from MongoDB
  const [tasks, setTasks]     = useState([]);
  const [newTask, setNewTask] = useState("");

  // Load todos from backend on mount
  useEffect(() => {
    api.getTodos().then(res => setTasks(res.data));
    return () => {};
  }, []);

  function handleInputChange(event) {
    setNewTask(event.target.value);
  }

  async function addTask() {
    if (newTask.trim() === "") return;
    const res = await api.createTodo(newTask);
    setTasks([...tasks, res.data]);
    setNewTask("");
  };

  async function updateValue() {
    const res = await api.updateTodo(editId, newTask);
    setTasks(tasks.map(t => t._id === editId ? res.data : t));
    setNewTask("");
    setEditId(null);
  }

  async function deleteTask(id) {
    await api.deleteTodo(id);
    setTasks(tasks.filter(t => t._id !== id));
  }

  function editTask(task) {
    setEditId(task._id);
    setNewTask(task.text);
  }

  async function moveTaskUp(index) {
    if (index === 0) return;
    const res = await api.reorderTodos(tasks[index]._id, tasks[index - 1]._id);
    // Re-fetch to get updated order from DB
    const updated = await api.getTodos();
    setTasks(updated.data);
  }

  async function moveTaskDown(index) {
    if (index === tasks.length - 1) return;
    const res = await api.reorderTodos(tasks[index]._id, tasks[index + 1]._id);
    const updated = await api.getTodos();
    setTasks(updated.data);
  }

  return (
    <div className="to-do-list">
      <h1>To-Do-List</h1>
      <div>
        <input
          type="text"
          placeholder="Enter a task..."
          value={newTask}
          onChange={handleInputChange}
        />
        <button className="add-button" onClick={editId ? updateValue : addTask}>
          {editId ? "Update Task" : "Add Task"}
        </button>
      </div>

      <ol>
        {tasks.map((task, index) => (
          <li key={task._id}>
            <span className="text">{task.text}</span>
            <button className="edit-button"   onClick={() => editTask(task)}>Edit</button>
            <button className="delete-button" onClick={() => deleteTask(task._id)}>Delete</button>
            <button className="move-button"   onClick={() => moveTaskUp(index)}>👆</button>
            <button className="move-button"   onClick={() => moveTaskDown(index)}>👇</button>
          </li>
        ))}
      </ol>
    </div>
  );
}

export default Todolist;