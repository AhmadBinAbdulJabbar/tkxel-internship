const mongoose = require('mongoose');

const todoSchema = new mongoose.Schema({
    text: {
        type: String,
        required: true,
        trim: true
    },
    order: {type : Number, required: true},
}, {timestamps: true});

const Todo = mongoose.model('Todo', todoSchema);

module.exports = Todo;
 