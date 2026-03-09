import discord

class PaginatedEmbedView(discord.ui.View):
    """A reusable pagination view for embeds."""
    
    def __init__(self, embeds, timeout=None):
        super().__init__(timeout=timeout)
        self.page = 0  # Keeps track of which embed is displayed
        self.embeds = embeds  # Accepts a list of embeds

    async def update_embed(self, interaction: discord.Interaction):
        """Updates the embed based on the current page number."""
        self.page = max(0, min(self.page, len(self.embeds) - 1))
        await interaction.response.edit_message(embed=self.embeds[self.page], view=self)

    @discord.ui.button(label="◀️ Previous", style=discord.ButtonStyle.secondary)
    async def previous_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.page -= 1
        await self.update_embed(interaction)

    @discord.ui.button(label="Next ▶️", style=discord.ButtonStyle.secondary)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.page += 1
        await self.update_embed(interaction)


######################################### Command Guide Panel Config #########################################
class HelpTicketGuideView(PaginatedEmbedView):
    """Help Ticket Guide with paginated bot commands."""
    
    def __init__(self):
        
        embeds = [

            #### Page 1 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/oc2_payouts**\n"
                    "*Tracks money gained from successful OC2.0 Results, divides money based on faction and payout structure.*\n\n"
                    "**faction** = Faction to issue payouts to\n"
                    "**starting_crime_id** = Crime ID to start iterating from\n"
                    "**payout_type** = Choose between Pay per Crime or a Pooled Payout structure\n"
                    "**faction_cut** = Percentage of cut for the faction to keep"
                ),
                color=discord.Color.blue()
            ).set_footer(text="Page 1"),

            #### Page 2 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/war_payouts**\n"
                    "*Divides and calculates war payments from user arguments to each member on their war contribution*\n\n"
                    "**yourfaction** = Faction to issue payouts to\n"
                    "**enemyfactionid** = Faction ID of the opposing faction you warred\n"
                    "**total** = Total amount you would like to distribute for payouts\n"
                    "**warweight** = Weighting for war hits\n"
                    "**chainweight** = Weighting for chain hits\n"
                    "**assistweight** = Weighting for assists\n"
                    "**interruptweight** = Weighting for interrupts\n"
                ),
                color=discord.Color.blue()
            ).set_footer(text="Page 2"),
            
            #### Page 3 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/playergraph**\n"
                    "*Creates a line chart using arguments for player ID, chosen stat, and amount of days, and sends as png to discord*\n\n"
                    "**playerid** = ID of the player to track\n"
                    "**stat** = The stat to track\n"
                    "**days** = The number of days of data to fetch\n"
                ),
                color=discord.Color.blue(),
            ).set_footer(text="Page 3"),

            #### Page 4 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/playerinfo**\n"
                    "*Creates a summary of multiple stats*\n\n"
                    "**playerid** = ID of the player to track\n"
                    "**days** = The number of days of data to fetch\n"
                ),
                color=discord.Color.blue(),
                
            ).set_footer(text="Page 4"),

            #### Page 5 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/factiontable**\n"
                    "*Creates a top or bottom ranking for faction members from a requested faction ID for a given stat*\n\n"
                    "**factionid** = ID of the faction to gather data on\n"
                    "**days** = The number of days of data to fetch\n"
                    "**ranking** = Variable for amount of members to display in the top or bottom table\n"
                    "**ranktype** = Top or Bottom\n"
                    "**stat** = Stat to compare\n"
                ),
                color=discord.Color.blue(),
                
            ).set_footer(text="Page 5"),

            #### Page 6 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/compare_member_data**\n"
                    "*Compares member data across multiple user provided faction IDs for multiple user stats*\n\n"
                    "**factionids** = Input multiple faction IDs separated by a space\n"
                    "**days** = The number of days of data to fetch\n"
                ),
                color=discord.Color.blue(),
                
            ).set_footer(text="Page 6"),
            
            #### Page 7 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/faction_spies**\n"
                    "*Pulls battle stat spies of every faction member from a requestd faction ID, and sends as embed for each member to discord with an attack link*\n\n"
                    "**factionid** = Faction to pull spies from TS on\n"
                ),
                color=discord.Color.blue(),
                
            ).set_footer(text="Page 7"),

            #### Page 8 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/exportspies**\n"
                    "*Saves all spies from requested faction as an xlsx and exports to discord*\n\n"
                    "**factionid** = Faction to pull spies from TS on\n"
                ),
                color=discord.Color.blue(),
                
            ).set_footer(text="Page 8"),

            #### Page 9 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/compare_fac_stats**\n"
                    "*Compares faction spies of two factions as a barchart*\n\n"
                    "**faction1_id** = ID of the first faction\n"
                    "**faction2_id** = ID of the second faction\n"
                    "**stat_range** = Low, Mid, or High BS range comparison\n"
                ),
                color=discord.Color.blue(),
                
            ).set_footer(text="Page 9"),

            #### Page 10 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/graph activity\n**"
                    "*Creates a graph showing the activity of a faction or player over the past 30 days*\n\n"
                    "**Type** = Choose between: average of number of faction members that have been online in an hour, average numbers of active minutes in an hour (active minutes as: number of players seen online for each minute of an hour) or player active minutes\n"
                    "**color**_scale** = Absolute uses fixed thresholds which can be used to compare entities. Relative colors the fields based on min and max values within the single chart\n"
                    "**Input = Name or ID of the faction or player\n"
                ),
                color=discord.Color.blue(),
                
            ).set_footer(text="Page 10"),

            #### Page 11 ####
            discord.Embed(
                title="Command Guide",
                description=(
                    "**/compare activity\n**"
                    "*Creates a graph comparing the activity of two factions or players over the past 30 days. The resulting number will be positive if faction/player 1 has more activity and negative when faction/player 2 has more activity*\n\n"
                    "**Type** = Choose between: average of number of faction members that have been online in an hour, average numbers of active minutes in an hour (active minutes as: number of players seen online for each minute of an hour) or player active minutes\n"
                    "**Input1** = Name or ID of the first faction or player\n"
                    "**Input2 =  Name or ID of the second faction or player\n"
                ),
                color=discord.Color.blue(),
                
            ).set_footer(text="Page 11"),


            #### Page 12 ####
            #### Page 13 ####


        ]
        
        super().__init__(embeds)

######################################### FAQ Panel Config #########################################
class FAQGuideView(PaginatedEmbedView):
    """FAQ Guide with paginated common questions."""
    
    def __init__(self):
        embeds = [

            #### FAQ Page 1 ####
            discord.Embed(
                title="FAQ",
                description=(
                    "**The Bot is not responding or no commands are working**\n\n"
                    
                    
                    "*The Bot may be down for maintenance or due to a technical issue*\n\n"
                    
                    
                    "**SOLUTION**\n\n"
                    
                    
                    "**STEP 1)**\n"
                    "Verify if the Bot you are trying to use **is online** in the channel member list\n\n"


                    "**STEP 2)**\n"
                    "If the Bot **is online**, please use the Command Guide to ensure you are inputting the parameters properly\n\n"


                    "**STEP 3)**\n"
                    "If you are still having issues, you may open an 'Ask for Help' ticket, and click the button to indicate the Bot you are having issues using"
                    
                    
                ),
                color=discord.Color.blue()
            ).set_footer(text="Page 1"),


            #### FAQ Page 2 ####
            discord.Embed(
                title="FAQ",
                description=(
                    "**Graph/Compare Faction or User activity is not available with Bot2**\n\n"
                    
                    
                    "*If there is no faction or user activity data available..."
                    "It's likely because the faction or faction the user is a member in has not been setup for tracking.*\n\n"
                    
                    
                    "**SOLUTION**\n\n"
                    
                    
                    "**STEP 1)**\n"
                    "Verify if the users faction is being tracked.  Run the command /faction list_tracked\n\n"
                    
                    "**STEP 2)**\n"
                    "If the faction was not present in the list. Run the command /faction add\n\n" 


                    "**STEP 3)**\n"
                    "The command gathers data on all users in the faction, so you will need to wait 30 days for the data to populate\n\n"
                    
                    
                    "**STEP 4)**\n"
                    "If you are still having issues, you may open an Ask for Help or Bugs and Issues Ticket. Once opened click 'Bot2'"
                ),
                color=discord.Color.blue()
            ).set_footer(text="Page 2"),


            #### FAQ Page 3 ####



            #### FAQ Page 4 ####



            #### FAQ Page 5 ####



            #### FAQ Page 6 ####



            #### FAQ Page 7 ####


        ]

        super().__init__(embeds)
