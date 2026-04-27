const express = require('express');
const path = require('path');
const cookieParser = require('cookie-parser');
const { connectToMongoDB } = require('./connect');
// const { restrictToLoggedInUsersOnly, checkAuth} = require('./middlewares/auth');
const { checkAuthentication,restrictTo } = require('./middlewares/auth');

const URL = require('./models/urls');

// routes
const urlRoute = require('./routes/urls');
const staticRoute = require('./routes/staticRouter');
const userRoute = require('./routes/user');

const app = express();
const PORT = 8001;

connectToMongoDB("mongodb://localhost:27017/short-url").then(() => {
    console.log("Connected to MongoDB");
}).catch((err) => {
    console.error("Failed to connect to MongoDB", err);
});

app.set('view engine', 'ejs');

app.set('views', path.resolve("./views"));

app.use(express.json());
app.use(express.urlencoded({extended: false}));
app.use(cookieParser());
app.use(checkAuthentication);



app.use("/url", restrictTo(["NORMAL"]) ,urlRoute);
app.use("/", staticRoute);
app.use("/user", userRoute);



app.get("/test", async (req, res) => {
    const allUrls = await URL.find({});
    return res.render("home", {urls : allUrls });
    // return res.end(`
    //     <html>
    //         <head></head>
    //         <body>
    //             <ul>
    //                 <ol>
    //                 ${allUrls.map(url => `<li>${url.shortId} - ${url.redirectURL} - ${url.visitHistory.length}</li>`).join("")}
    //                 </ol>
    //             </ul>
    //         </body>
    //     </html>
    //     `)
    // return res.end("<h1>Hey from server.</h1>");
});


app.get("/:shortId", async (req, res) => {
    const shortId = req.params.shortId;
    const entry = await URL.findOneAndUpdate({
        shortId
    }, { $push: {
        visitHistory: {
            timestamp: Date.now(),
        },
    }})

    res.redirect(entry.redirectURL);
});

app.listen(PORT, () => console.log(`Server is running. Go to http://localhost:${PORT}`));

