import axios from 'axios';

const api = axios.create({
    baseURL: 'http://localhost:5000/api/todos',
});

export const getTodos = () => api.get("/");
export const createTodo = (text) => api.post("/", { text });
export const updateTodo = (id, text) => api.put(`/${id}`, { text });
export const deleteTodo = (id) => api.delete(`/${id}`);
export const reorderTodos = (id1, id2) => api.patch("/reorder", {id1, id2});