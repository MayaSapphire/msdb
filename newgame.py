from discord.ui import Modal, UserSelect, View, Button, TextInput
import discord

async def doWizard(interaction: discord.Interaction):

    gameName = await interaction.response.send_modal(ShortStringModal())

    view = MultiUserView()
    await interaction.channel.send(content="Select users to add to the new game:", view=view)

class ShortStringModal(Modal, title="User Input Required"):
    # Create the text input field
    user_input = TextInput(
        label="What should the new game's name be?",
        placeholder="Type a short string...",
        style=discord.TextStyle.short,
        required=True,
        max_length=50
    )

    async def on_submit(self, interaction: discord.Interaction):
        # Access the user's string
        result = self.user_input.value
        # Acknowledge the interaction and send back the string
        return result



class MultiUserView(View):
    def __init__(self):
        super().__init__(timeout=None)  # No timeout for the view

    @discord.ui.select(cls=UserSelect, placeholder="Select users...", min_values=1, max_values=20)
    async def select_users(self, interaction: discord.Interaction, select: UserSelect):
        # select.values provides the list of selected discord.User/Member objects
        names = ", ".join([user.mention for user in select.values])
        await interaction.response.edit_message(content=f"Selected: {names}", view=None)
