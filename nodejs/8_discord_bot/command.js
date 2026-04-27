import { REST, Routes } from 'discord.js';

const commands = [
  {
    name: 'create',
    description: 'Creates a new short URL',
  },
];

const rest = new REST({ version: '10' }).setToken("DISCORD_TOKEN_REMOVED");

try {
  console.log('Started refreshing application (/) commands.');

  await rest.put(Routes.applicationCommands("1496030278647287940"), { body: commands });

  console.log('Successfully reloaded application (/) commands.');
} catch (error) {
  console.error(error);
}