const express = require('express');

const {connectMongoDb} = require("./connection");

const {logReqRes} = require("./middlewares");   

const userRouter = require("./routes/user");

const app = express();
const PORT = 8000;

// Database Connection
connectMongoDb("mongodb://127.0.0.1:27017/youtube-app-1");

// Middleware - Plugin 
app.use(express.urlencoded({extended: false}));

app.use(logReqRes("logs.txt"));

// Routes
app.use("/api/users", userRouter);

app.listen(PORT, () => console.log(`Server started go to http://localhost:${PORT}`));
