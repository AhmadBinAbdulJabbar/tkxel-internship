import { Client, Events, GatewayIntentBits } from "discord.js";
import dotenv from "dotenv";

dotenv.config();

const client = new Client({
  intents: [
    GatewayIntentBits.Guilds,
    GatewayIntentBits.GuildMessages,
    GatewayIntentBits.MessageContent,
  ],
});

client.on("messageCreate", (message) => {
    if(message.content.startsWith("create")){
        const url = message.content.split(" ")[1];
        if(!url){
            message.reply("Please provide a URL to shorten.");
            return;
        }
        // Here you can add your URL shortening logic and reply with the shortened URL
        // message.reply(`Shortened URL for ${url} is: <shortened_url>`);
        return message.reply({
            content: "Generating short ID for " + url,
        })

    }
if (message.author.bot) return;
    message.reply("Hello, From bot!");
});

client.on("interactionCreate", (interaction) => {
  if (!interaction.isChatInputCommand()) return;
    console.log(interaction);
});

client.login(
  process.env.DISCORD_TOKEN,
);
