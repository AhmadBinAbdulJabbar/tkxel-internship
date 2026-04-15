const http = require('http');
const express = require('express');


const app = express();
app.get("/", (req, res) => {
    return res.send("Home Page");
})

app.get("/about", (req,res) => {
    return res.send(`About Page - Hi ${req.query.name} and your age is ${req.query.age || "unknown"}`);
})

app.listen(8000, () => console.log("server started!"));


// const myServer = http.createServer(app);
// myServer.listen(8000, () => console.log("server started!"));


