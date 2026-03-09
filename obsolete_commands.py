##############################################################################################

    
'''def update_excluded_ids(exclusion_list):
    global excluded_ids
    global blacklisted_ids

    # Combine exclusion_list with blacklisted_ids, ensuring no duplicates
    exclusion_set = set(exclusion_list) | set(blacklisted_ids)
    excluded_ids = list(exclusion_set)

    logging.info(f"Excluded IDs updated: {excluded_ids}")

def load_blacklisted_ids():
    global blacklisted_ids
    global blacklist_file
    try:
        with open(blacklist_file, "r") as blacklist:
            blacklisted_ids = [int(id.strip()) for id in blacklist.readlines()]
    except FileNotFoundError:
        blacklisted_ids = []'''

################################################################################################

'''@client.tree.command(name="exclude", description="Exclude ID(s) from PA planning")
async def exclude(interaction: discord.Interaction, *, ids: str):
    global excluded_ids
    

    try:
        # Convert the single ID string into a list of integers
        id_list = [int(id) for id in ids.split()]

        # Update excluded_ids by merging it with id_list and blacklisted_ids
        update_excluded_ids(id_list)

        await interaction.response.send_message(f"Excluded IDs: {excluded_ids}")
    except ValueError:
        await interaction.response.send_message("Invalid ID(s). Please provide numeric IDs.", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"An error occurred: {e}")'''

####################### [SC2] PA Team Plan Command ###############################################################

'''@client.tree.command(name="plan", description="Creates the amount of PA teams you want planned")
async def plan(interaction: discord.Interaction, num_teams: int):
    await interaction.response.defer()
    
    global excluded_ids
    
    # Load blacklisted IDs and update excluded_ids before planning
    load_blacklisted_ids()
    update_excluded_ids([])

    #carbon_api_key = "api_key"

    
    try:
        rank_api_url = f"https://api.torn.com/faction/8706?selections=crimeexp&key={await fac_key_rotator.get_key()}"
        name_api_url = f"https://api.torn.com/faction/8706?selections=basic&key={await key_rotator.get_key()}"

        response1 = requests.get(rank_api_url)
        response2 = requests.get(name_api_url)

        if response1.status_code == 200 and response2.status_code == 200:
            rank_data = json.loads(response1.text)["crimeexp"]
            name_data = json.loads(response2.text)["members"]
            ce_rank_list = []  # Initialize ce_rank_list
            
            await interaction.followup.send("*PA Teams are being generated. Please wait before sending another command.*", ephemeral=True)
         
            for rank, memid in enumerate(rank_data, start=1):
                member_info = name_data.get(str(memid))
                if member_info:
                    mem_name = member_info["name"]
                    ce_rank_list.append({"Rank": rank, "Member Name": mem_name, "Member ID": memid})
            
            # Convert ce_rank_list to DataFrame
            ce_df = pd.DataFrame(ce_rank_list)

            team_size = 4  # Define team size

            # Adjust the number of strongest members based on the requested number of teams
            num_members = num_teams * team_size

            # Exclude inactive members
            #excluded_ids = []
            for member_id, member_info in name_data.items():
                relative_time = member_info["last_action"]["relative"]
                status_details = member_info["status"]["details"]

                #Ignore if status details include "resting in peace"
                if "Resting in Peace" in status_details:
                    continue

                if "day ago" in relative_time or "days ago" in relative_time:
                    time_parts = relative_time.split()
                    if time_parts[0].isdigit():  # Ensure the first part is numeric
                        days_ago = int(time_parts[0])
                    else:
                        continue  # Skip invalid entries

            
            await interaction.channel.send(f"Excluded IDs: {excluded_ids}")


            logging.info(f"Excluded IDs updated: {excluded_ids}")
                
            # Filter out excluded IDs from ce_df
            ce_df = ce_df[~ce_df['Member ID'].isin(excluded_ids)]

            # Sort the DataFrame by rank and select the top `num_members`
            ce_df = ce_df.nsmallest(num_members, 'Rank')

            # Calculate the number of rows per group
            rows_per_group = len(ce_df) // team_size

            # Divide the DataFrame into even groups
            groups = [ce_df.iloc[i:i + rows_per_group].copy() for i in range(0, len(ce_df), rows_per_group)]

            # List to keep track of used rows
            used_rows = set()

            # Exclude weakest members from the last group if the total number of members is not divisible by team_size
            remainder = len(ce_df) % team_size
            if remainder > 0:
                weakest_members = groups[-1].nsmallest(remainder, 'Rank')
                groups[-1] = groups[-1][~groups[-1].index.isin(weakest_members.index)]

            #print(groups)  # Add this line to inspect the structure of groups
            
            # Modify the loop for planning teams
            for i in range(num_teams):
                # Initialize a list to store the members for the current team
                team_members = []

                # Add the strongest member from the current group
                team_members.append(groups[0].iloc[i])

                # Add the weakest members from the other groups
                for j in range(1, team_size):
                    available_rows = groups[j][~groups[j].index.isin(used_rows)]
                    if not available_rows.empty:
                        weakest_member = available_rows.nlargest(1, 'Rank').iloc[0]
                        team_members.append(weakest_member)
                        used_rows.add(weakest_member.name)  # Mark the row as used

                # Send the team message
                team_link = f"[Team {i+1}](https://www.torn.com/factions.php?step=your&type=1#/tab=crimes)"
                await interaction.channel.send(f"**{team_link}:**")
                for member in sorted(team_members, key=lambda x: x['Rank']):
                    await interaction.channel.send(f"{member['Rank']} {member['Member Name']} [{member['Member ID']}]")

                # Debug print
                print("-------------------------")
                print("Teeam planned successfully")
                print("-------------------------")
        
        else:
            await interaction.response.send_message("Error: Unable to fetch data from the API.", ephemeral=True)

    except Exception as e:
        print(f"An error occurred: {e}")'''

################################################ [SC3] PA Summary Command ################################################

'''@client.tree.command(name="ocsummary", description="Provides a summary of the latest PA results and CE Rankings")
async def summary(interaction: discord.Interaction):
    
    await interaction.response.defer()

    
    #carbon_api_key = "api_key"
    

    # Initialize variables
    sum_gained = 0
    successful_pa_count = 0  
    total_pa_count = 0 
    formatted_sum_gained = ""
    formatted_lead_payout = ""
    formatted_mem_payout = ""
    
    try:
        # Define API URLs
        api_url = f"https://api.torn.com/faction/8706?selections=crimes&key={await fac_key_rotator.get_key()}"
        rank_api_url = f"https://api.torn.com/faction/8706?selections=crimeexp&key={await fac_key_rotator.get_key()}"
        name_api_url = f"https://api.torn.com/faction/8706?selections=basic&key={await key_rotator.get_key()}"

        # Calculate the unix time for the last 7 days
        latest_results = int(time.time()) - (7 * 24 * 3600)

        # Setup the response as requests.get
        response = requests.get(api_url)
        response_rank = requests.get(rank_api_url)
        response_name = requests.get(name_api_url)

        if response.status_code == 200 and response_rank.status_code == 200 and response_name.status_code == 200:
            data = json.loads(response.text)
            rank_data = json.loads(response_rank.text)["crimeexp"]
            name_data = json.loads(response_name.text)["members"]

            # Access the "crimes" section of the JSON
            crime_data = data["crimes"]

            # Iterate through each crime
            for crime_info in crime_data.values():
                # Check if the crime is labeled PA and if it's happened in the last 7 days
                if crime_info.get("crime_name") == "Political Assassination" and \
                    crime_info.get("time_completed") >= latest_results:

                    total_pa_count += 1
                    
                # Check if the result was successful
                if crime_info.get("crime_name") == "Political Assassination" and crime_info.get("success", 0) == 1 and \
                    crime_info.get("time_completed") >= latest_results:
                    
                    successful_pa_count += 1
                    # Extract lead ID and member IDs
                    sum_gained += crime_info.get("money_gain", 0)

            # Calculate shares and averages
            faction_share = sum_gained * 0.1
            mem_share = sum_gained - faction_share
            
            pa_mems = successful_pa_count * 3
            pa_leads = total_pa_count

            x = sum_gained / (pa_mems + 2 * pa_leads)

            lead_pay = x * 2
            mem_pay = x

            success_rate = int(successful_pa_count / total_pa_count * 100)

            # Get current date
            current_date = datetime.now().strftime('%Y-%m-%d')

            # Format shares and averages
            formatted_faction_share = "${:,.0f}".format(faction_share)
            formatted_mem_share = "${:,.0f}".format(mem_share)
            formatted_lead_payout = "${:,.0f}".format(lead_pay)
            formatted_mem_payout = "${:,.0f}".format(mem_pay)
            formatted_sum_gained = "${:,.0f}".format(sum_gained)

            # Create a new workbook
            wb = Workbook()
            
            # Create the Summary sheet
            ws1 = wb.active
            ws1.title = "Summary"
            headers1 = ["Total PA", "Successful PA", "Total PA Income", "Lead Payout", "Member Payout", "Date"]
            ws1.append(headers1)
            row_data1 = [
                total_pa_count,
                successful_pa_count,
                formatted_sum_gained,
                formatted_lead_payout,
                formatted_mem_payout,
                current_date
            ]
            ws1.append(row_data1)

            # Create the CE Rank List sheet
            ws2 = wb.create_sheet(title="CE Rank List")
            ce_rank_headers = ["Rank", "Member Name", "Member ID"]
            ws2.append(ce_rank_headers)
            
            for rank, memid in enumerate(rank_data, start=1):
                member_info = name_data.get(str(memid))
                if member_info:
                    mem_name = member_info["name"]
                    ws2.append([rank, mem_name, memid])
            
            # Save the workbook to a BytesIO object
            file_stream = BytesIO()
            wb.save(file_stream)
            file_stream.seek(0)

            # Create a discord.File object
            file = discord.File(file_stream, filename=f"PA_Summary_&_CE_Ranking_{current_date}.xlsx")

            # Create and send the embed
            embed = discord.Embed(
                colour=discord.Colour.blue(),
                description=f"Total PA: {total_pa_count}\n"
                f"Successful PA: {successful_pa_count}\n"
                f"Success Rate: {success_rate}%\n"
                f"Total PA Income: {formatted_sum_gained}\n"
                f"Lead Payout: {formatted_lead_payout}\n"
                f"Member Payout: {formatted_mem_payout}\n",
                title="PA Summary"
            )
            
            # Send the embed and the file
            await interaction.followup.send(embed=embed, file=file)

        else:
            await interaction.followup.send("Failed to retrieve data from the API.")

    except Exception as e:
        print(f"An error occurred: {e}")
        await interaction.followup.send("An error occurred while processing the request.")'''


################################################ [SC4] PA Payments Function ################################################

'''@client.tree.command(name="ocpayouts", description="Calculates and provides payout links from the latest PA results")
async def ocpayouts(interaction: discord.Interaction):
    await interaction.response.defer()

    carbon_api_key = "api_key"
    

    try:

        # Define API URL
        api_url = f"https://api.torn.com/faction/8706?selections=crimes&key={await fac_key_rotator.get_key()}"
        
        # Calculate the unix time for the last 7 days
        latest_results = int(time.time()) - (7 * 24 * 3600)

        # Setup the response as requests.get
        response = requests.get(api_url)

        # If the response is correct, process the data
        if response.status_code == 200:
            
            data = json.loads(response.text)
   
            # Access the "crimes" section of the JSON
            crime_data = data["crimes"]

            # Initialize sum of money gained and PA count
            sum_gained = 0
            successful_pa_count = 0
            total_pa_count = 0

            # Initialize PA lead id set and member id list
            pa_ids = set()
            mem_ids = []
            payouts = []

            await interaction.followup.send("*Payment links processing. Please wait before sending another command.*", ephemeral=True)

            # Iterate through each crime
            for crime_id, crime_info in crime_data.items():

                # Check if the crime is labeled PA and if it's happened in the last 7 days
                if crime_info.get("crime_name") == "Political Assassination" and \
                    crime_info.get("time_completed") >= latest_results:
                    
                    total_pa_count += 1
                    participants = crime_info.get("participants")
                    lead_id = list(participants[0].keys())[0]
                    pa_ids.add(lead_id)

                    # Check if the result was successful
                    if crime_info.get("success", 0) == 1 and \
                    crime_info.get("time_completed") >= latest_results:
                        successful_pa_count += 1

                        # Extract lead ID and member IDs
                        mem_ids.extend(list(participant.keys())[0] for participant in participants[1:])
                        
                        # Accumulate money gained
                        sum_gained += crime_info.get("money_gain", 0)

            # Format sum_gained as a dollar amount with commas
            formatted_sum_gained = "${:,.0f}".format(sum_gained)

            # Calculate shares and averages
            faction_share = sum_gained * 0.1
            mem_share = sum_gained - faction_share
            pa_avg = sum_gained / total_pa_count
        
            pa_mems = successful_pa_count * 3
            pa_leads = total_pa_count

            x = sum_gained / (pa_mems + 2 * pa_leads)

            lead_pay = x * 2
            mem_pay = x

            # Append payout information to the list
            payouts.append({"id": lead_id, "amount": lead_pay, "link": f"https://www.torn.com/factions.php?step=your#/tab=controls&addMoneyTo={lead_id}&money={int(lead_pay)}"})
                        
            for mem_id in mem_ids:
                payouts.append({"id": mem_id, "amount": mem_pay, "link": f"https://www.torn.com/factions.php?step=your#/tab=controls&addMoneyTo={mem_id}&money={int(mem_pay)}"})

            # Fetch names for PA leads and members concurrently
            fetch_lead_names = [user_fetcher.get_user_name(lead_id) for lead_id in pa_ids]
            fetch_mem_names = [user_fetcher.get_user_name(mem_id) for mem_id in mem_ids]

            pa_lead_names = dict(zip(pa_ids, await asyncio.gather(*fetch_lead_names)))
            mem_names = dict(zip(mem_ids, await asyncio.gather(*fetch_mem_names)))

            # Format shares and averages
            formatted_faction_share = "${:,.0f}".format(faction_share)
            formatted_mem_share = "${:,.0f}".format(mem_share)
            formatted_pa_avg = "${:,.0f}".format(pa_avg)

            # Print summary
            summary_message = (
                f"Total PA: {len(pa_ids)}\n"
                f"Successful PA: {successful_pa_count}\n"
                f"Total PA Income: {formatted_sum_gained}\n"
            )

        
            
            # Initialize the iteration
            i = 1

            # Send payout links for PA leads
            base_url = "https://www.torn.com/factions.php?step=your#/tab=controls&addMoneyTo="
            for lead_id, name in pa_lead_names.items():
                lead_url = base_url + str(lead_id) + "&money=" + str(int(lead_pay))

                # Construct the message with the PA lead number, name, and the link
                pa_lead_message = f"Lead {i}: {name} - [Payout Link]({lead_url})"

                # Increment the iteration    
                i += 1

                # Send the PA Lead message to Discord
                await interaction.channel.send(pa_lead_message)

            # Send payout links for members
            for i, mem_id in enumerate(mem_ids, start=1):
                mem_name = mem_names.get(mem_id, "Unknown")  # Default to "Unknown" if name not fetched
                mem_url = base_url + str(mem_id) + "&money=" + str(int(mem_pay))

                # Construct the message with the PA member number, name, and the link
                pa_mem_message = f"Member {i}: {mem_name} - [Payout Link]({mem_url})"

                # Increment the iteration    
                i += 1

                # Send the PA Member message to Discord
                await interaction.channel.send(pa_mem_message)

            # Send Payouts finalized message after the iterations are finished
            await interaction.channel.send("**Payout Links Finalized**")


        else: 
            print(f"Error: {response.status_code}")

    except Exception as e:
        print(f"An error has occurred: {e}")'''
    
        
################################################ [SC6] Add Chain ID(s) Function ################################################

'''@client.tree.command(name="addchain", description="Adds Chain ID(s) for war payouts")
async def addchain(interaction: discord.Interaction, *, ids: str):
  

    try:

        #Split the string of space-separated chain IDs into a list of strings
        chain_ids = ids.split()

        #Convert the list of chain IDs from strings to integers
        chain_list = [int(id) for id in chain_ids]

        update_chain_ids(chain_list)

        await interaction.response.send_message(f"Added Chain ID(s): {chain_list}")

    except ValueError:
        await interaction.response.send_message("Invalid ID(s). Please provide numeric ID(s).", ephemeral=True)


# Modify the ~exclude command to store chain IDs in a list
        
def update_chain_ids(chain_list):
    global chain_ids
    chain_ids = chain_list
    logging.info(f"Chain ID(s) updated: {chain_ids}")'''

################################################  OLD Payments Function ################################################

'''@client.tree.command(name="warpayments", description="Calculates and sends payouts for war contributions")
async def warpayments(interaction: discord.Interaction, total: int, warweight: float, chainweight: float, assistweight: float):
    
    await interaction.response.defer()

    try:
        # Dictionary to store aggregated member contributions across all chain IDs
        member_contributions = {}
        await interaction.followup.send("*Payment links processing. Please wait before sending another command.*", ephemeral=True)

        for chain_id in chain_ids:
            # API url for attacks
            api_url = f"https://api.torn.com/torn/{chain_id}?selections=chainreport&key={await fac_key_rotator.get_key()}"

            # Create variable to call the API
            response = requests.get(api_url)

            # Check if the status code matches, run code if it does
            if response.status_code == 200:
                # Setup variable to load the response into a JSON
                data = json.loads(response.text)

                # Access the JSON chainreport data, save as variable war_data
                war_data = data["chainreport"]

                # Iterate over members in the chain report
                for member_id, member_info in war_data["members"].items():
                    # Initialize member's contributions if not already in the dictionary
                    if member_id not in member_contributions:
                        member_contributions[member_id] = {
                            'war': 0,
                            'chain_hits': 0,
                            'assist': 0
                        }

                    # Update member's contributions with current chain's data
                    member_contributions[member_id]['war'] += member_info.get('war', 0)
                    member_contributions[member_id]['chain_hits'] += max(0, member_info.get('attacks', 0) - member_info.get('war', 0) - (member_info.get('loss', 0) + member_info.get('escape', 0) + member_info.get('draw', 0)))
                    member_contributions[member_id]['assist'] += member_info.get('assist', 0)

        # Calculate the sum of weighted contributions of all members
        total_weighted_contributions = sum([
            (warweight if member_info['war'] != 0 else 0) * member_info['war'] +
            (chainweight if member_info['chain_hits'] != 0 else 0) * member_info['chain_hits'] +
            (assistweight if member_info['assist'] != 0 else 0) * member_info['assist']
            for member_info in member_contributions.values()
        ])

        # Check if total_weighted_contributions is not zero before calculating scaling_factor
        if total_weighted_contributions != 0 and (warweight != 0 or chainweight != 0 or assistweight != 0):
            # Calculate the scaling factor to ensure the total payment constraint
            scaling_factor = total / total_weighted_contributions
        else:
            scaling_factor = 0

        # Setup a list to store member payments for sorting
        member_payments = []

        # Create an XLSX workbook and worksheet
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "War Payments"

        # Add header row
        headers = ["Member Name", "Member ID", "War Hits", "Assists", "Chain Hits"]
        sheet.append(headers)

        # Calculate payments and write data to XLSX file
        async def fetch_member_name(member_id):
            try:
                return await user_fetcher.get_user_name(member_id)
            except Exception as e:
                print(f"Failed to fetch name for member {member_id}: {e}")
                return "Unknown"

        tasks = []
        for member_id, member_info in member_contributions.items():
            payments = scaling_factor * (
                (warweight if member_info['war'] != 0 else 0) * member_info['war'] +
                (chainweight if member_info['chain_hits'] != 0 else 0) * member_info['chain_hits'] +
                (assistweight if member_info['assist'] != 0 else 0) * member_info['assist']
            )
            member_payments.append((member_id, int(payments), member_info['war'], member_info['assist'], member_info['chain_hits']))
            tasks.append(fetch_member_name(member_id))

        names = await asyncio.gather(*tasks)

        # Sort member payments based on the payment value in descending order
        sorted_payments = sorted(zip(names, member_payments), key=lambda x: x[1][1], reverse=True)

        # Iterate over sorted payments to send messages and add rows to XLSX file
        for name, (member_id, payments, war_hits, assists, chain_hits) in sorted_payments:
            # Convert payments to a string with commas
            formatted_payments = "{:,}".format(payments)

            if payments > 0:
                # Construct the payment URL
                payment_url = f"https://www.torn.com/factions.php?step=your#/tab=controls&addMoneyTo={member_id}&money={payments}"

                # Create the war summary message
                warsummary_message = f"**{name}** [{member_id}]  ||  **Payout:** [${formatted_payments}]({payment_url})"

                # Send the war summary message to Discord
                await interaction.channel.send(warsummary_message)

            # Add data row to XLSX file
            sheet.append([name, member_id, war_hits, assists, chain_hits])
                
        # Save the workbook to a BytesIO object
        file_stream = BytesIO()
        workbook.save(file_stream)
        file_stream.seek(0)

        # Send the XLSX file as an attachment
        await interaction.channel.send(
            file=discord.File(fp=file_stream, filename=f"war_payments_{current_date}.xlsx"),
            content="**Payout Links Finalized**"
        )

    except Exception as e:
        print(f"An error occurred: {e}")
        await interaction.channel.send("An error occurred while processing the command.", ephemeral=True)'''

################################################ [SC17] Add to Blacklist ################################################

'''@client.tree.command(name="addtoblacklist", description="Adds player ID to PA blacklist")
async def addtoblacklist(interaction: discord.Interaction, player_id: int):
    
    global blacklisted_ids
    global blacklist_file

    try:
        if player_id in blacklisted_ids:
            await interaction.response.send_message(f"Player ID {player_id} is already in the blacklist.")
        else:
            blacklisted_ids.append(player_id)
            with open(blacklist_file, "a") as blacklist:
                blacklist.write(f"{player_id}\n")
            await interaction.response.send_message(f"Player ID {player_id} has been added to the blacklist.")
    except Exception as e:
        await interaction.response.send_message(f"An error occurred: {e}")'''

################################################ [SC18] Remove from Blacklist ################################################

'''@client.tree.command(name="removefromblacklist", description="Removes player ID from PA blacklist")
async def removefromblacklist(interaction: discord.Interaction, player_id: int):
    
    global blacklisted_ids
    global blacklist_file

    try:
        if player_id not in blacklisted_ids:
            await interaction.response.send_message(f"Player ID {player_id} was not found in the blacklist.")
        else:
            blacklisted_ids.remove(player_id)
            with open(blacklist_file, "w") as blacklist:
                for id in blacklisted_ids:
                    blacklist.write(f"{id}\n")


            await interaction.response.send_message(f"Player ID {player_id} has been removed from the blacklist.")
    except ValueError:
        await interaction.response.send_message(f"Player ID {player_id} is not in the blacklist.", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"An error occurred: {e}")'''

################################################ [SC19] View Blacklist ################################################

'''@client.tree.command(name="viewblacklist", description="Shows IDs currently in the blacklist")
async def viewblacklist(interaction: discord.Interaction):
    global blacklist_file

    try:
        with open(blacklist_file, "r") as blacklist:
            content = blacklist.read().strip()
    
        if content:
            await interaction.response.send_message(f"Blacklisted IDs:\n{content}")
        else:
            await interaction.response.send_message("The blacklist is currently empty.")
    except FileNotFoundError:
        await interaction.response.send_message("The blacklist file was not found.", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"An error occurred: {e}")'''

####################################### Newsie Alerts ##################################################

'''@tasks.loop(minutes=1)
async def startstakeout():
    global stakeout_ids, last_newsletter_counts, ping_faction

    guild_id = ""
    test_guild_id = ""

    fac1_ping_channel_id = ""
    fac2_ping_channel_id = ""
    fac3_ping_channel_id = ""
    test_ping_channel_id = ""
    
   
    role_name = None
    ping_channel_id = None
    guild_id = None

    logging.info(f"Selected role: {ping_faction}")

    if ping_faction == "fac1":
        role_name = "fac1"
        ping_channel_id = fac1_ping_channel_id
        guild_id = guild_id
    elif ping_faction == "fac2":
        role_name = "fac2"
        ping_channel_id = fac2_ping_channel_id
        guild_id = guild_id
    elif ping_faction == "fac3":
        role_name = "fac3"
        ping_channel_id = fac3_ping_channel_id
        guild_id = guild_id
    elif ping_faction == "test":
        role_name = "test"
        ping_channel_id = test_ping_channel_id
        guild_id = test_guild_id
    else:
        logging.error(f"Invalid role selected: {ping_faction}")
        return

    ping_channel = client.get_channel(ping_channel_id)
    guild = client.get_guild(guild_id)

    if guild is None:
        logging.error(f"Guild with ID {guild_id} not found.")
        return

    ping_role = discord.utils.get(guild.roles, name=role_name)

    if ping_role is None:
        await ping_channel.send("Role not found!", ephemeral=True)
        return

    for user_id in stakeout_ids:
        try:
            api_url = f"https://api.torn.com/user/{user_id}?selections=personalstats&key={await key_rotator.get_key()}"

            async with aiohttp.ClientSession() as session:
                retries = 3
                for attempt in range(retries):
                    try:
                        async with session.get(api_url) as api_response:
                            if api_response.status != 200:
                                raise Exception(f"API request failed with status {api_response.status}")

                            newsletter_report = await api_response.json()
                            current_newsletters = newsletter_report["personalstats"].get("factionmailssent", 0)

                            if user_id not in last_newsletter_counts:
                                last_newsletter_counts[user_id] = current_newsletters
                                logging.info(f"Initialized last_newsletter_counts for user {user_id} with value {current_newsletters}")
                                continue

                            last_newsletters = last_newsletter_counts.get(user_id, 0)

                            if current_newsletters > last_newsletters:
                                last_newsletter_counts[user_id] = current_newsletters
                                name = await user_fetcher.get_user_name(user_id)
                                await ping_channel.send(f"{ping_role.mention} {name} [{user_id}] sent a newsletter!")

                            break

                    except Exception as e:
                        logging.error(f"Attempt {attempt + 1} for user {user_id} failed: {e}")
                        if attempt + 1 == retries:
                            await ping_channel.send(f"An error has occurred after {retries} attempts for user {user_id}: {e}")

        except Exception as e:
            logging.error(f"An error has occurred for user {user_id}: {e}")
            await ping_channel.send(f"An error has occurred: {e}")



@client.tree.command(name="stalknewsletters", description="Adds ID(s) to stalk their newsletters sent")
@app_commands.describe(role="Role to Ping")
@app_commands.choices(role=[
    app_commands.Choice(name="fac1", value="fac1"),
    app_commands.Choice(name="fac2", value="fac2"),
    app_commands.Choice(name="fac3", value="fac3"),
    app_commands.Choice(name="Test", value="test"),
])
async def stalknewsletters(interaction: discord.Interaction, *, ids: str, role: app_commands.Choice[str]):
    global stakeout_ids, last_newsletter_counts, ping_faction

    await interaction.response.defer()

    try:
        stakeout_id_list = [int(id) for id in ids.split()]
        stakeout_list = [id for id in stakeout_id_list if id not in stakeout_ids]
        stakeout_ids.extend(stakeout_list)

        ping_faction = role.value

        for user_id in stakeout_list:
            if user_id not in last_newsletter_counts:
                api_url = f"https://api.torn.com/user/{user_id}?selections=personalstats&key={await key_rotator.get_key()}"

                async with aiohttp.ClientSession() as session:
                    retries = 3
                    for attempt in range(retries):
                        try:
                            async with session.get(api_url) as api_response:
                                if api_response.status == 200:
                                    newsletter_report = await api_response.json()
                                    current_newsletters = newsletter_report["personalstats"].get("factionmailssent", 0)
                                    last_newsletter_counts[user_id] = current_newsletters
                                    logging.info(f"Initialized last_newsletter_counts for user {user_id} with value {current_newsletters}")
                                    break
                        except Exception as e:
                            logging.error(f"Attempt {attempt + 1} for initializing user {user_id} failed: {e}")
                            if attempt + 1 == retries:
                                await interaction.channel.send(f"An error occurred after {retries} attempts to initialize user {user_id}: {e}")

        if not startstakeout.is_running():
            startstakeout.start()

        await interaction.followup.send(f"Stakeout IDs: {stakeout_ids}")

    except Exception as e:
        await interaction.followup.send(f"An error occurred: {e}")'''

################################################ Stop Stalking ###################################################################

'''@client.tree.command(name="stopstalking", description="Stops stalking IDs")
async def stopstalking(interaction: discord.Interaction):
    global stakeout_ids

    # Stop the task if running
    if startstakeout.is_running():
        startstakeout.stop()

    # Clear the stakeout IDs list
    stakeout_ids = []

    await interaction.response.send_message("Newsletter Stalking Stopped")'''


##################################################### War Panel ##########################################################
##################################################### War Panel Configuration ##########################################################

# Customizable field names and order for the embed
'''field_config = [
    {"key": "total_energy_used", "name": "Total Energy Used"},
    {"key": "energy_remaining", "name": "Estimated Energy Remaining"},
    {"key": "estimated_medical_cooldown", "name": "Estimated Medical Cooldown (hours)"},
    {"key": "estimated_booster_cooldown", "name": "Estimated Booster Cooldown (hours)"},
    {"key": "estimated_rev_percentage", "name": "Revive Chance"},
    {"key": "medicalitemsused", "name": "Medical Items Used"},
    {"key": "revivesreceived", "name": "Revives Received"},
    {"key": "xantaken", "name": "Xanax Taken"},
    {"key": "victaken", "name": "Vicodin Taken"},
    {"key": "overdosed", "name": "Overdoses"},
    {"key": "energydrinkused", "name": "Energy Drinks Used"},
    {"key": "refills", "name": "Energy Refills"},
    {"key": "jobpointsused", "name": "Job Points Used"},
]'''

##################################################### War Panel Source ##########################################################

'''warpanel_messages = {}  # Dictionary to store message references for each user ID

@client.tree.command(name="warpanel", description="Creates a War Panel for Tracked ID(s)")
async def warpanel(interaction: discord.Interaction, *, ids: str):

    global warpanel_ids
    warpanel_ids = [int(id.strip()) for id in ids.split()]  # Split by spaces instead of commas

    initial_values.clear()  # Clear initial values on new command
    await interaction.response.send_message("War panel IDs updated.", ephemeral=True)
    await fetch_initial_values(interaction)


async def fetch_initial_values(interaction: discord.Interaction):
    global warpanel_ids

    for user_id in warpanel_ids:
        embed = discord.Embed(title=f"War Panel", color=0x00ff00)
        embed.set_footer(text="Updates every 5 minutes")
        
        async def fetch_user_stats(user_id):
            api_url = f"https://api.torn.com/user/{user_id}?selections=personalstats&key={await key_rotator.get_key()}"
            async with aiohttp.ClientSession() as session:
                retries = 3
                report = None
                for attempt in range(retries):
                    try:
                        async with session.get(api_url) as api_response:
                            if api_response.status != 200:
                                raise Exception(f"API request failed with status {api_response.status}")
                            
                            report = await api_response.json()
                            
                            if "personalstats" not in report:
                                logging.error(f"Missing 'personalstats' for user {user_id}. Full report: {report}")
                                
                            return report
                    except Exception as e:
                        logging.error(f"Attempt {attempt + 1} for user {user_id} failed: {e}")
                        if attempt + 1 == retries:
                            logging.error(f"An error has occurred after {retries} attempts for user {user_id}: {e}")
                return report
            

        report = await fetch_user_stats(user_id)
        if report and "personalstats" in report:
            initial_values[user_id] = {
                "medicalitemsused": report["personalstats"].get("medicalitemsused", 0),
                "revivesreceived": report["personalstats"].get("revivesreceived", 0),
                "xantaken": report["personalstats"].get("xantaken", 0),
                "victaken": report["personalstats"].get("victaken", 0),
                "overdosed": report["personalstats"].get("overdosed", 0),
                "energydrinkused": report["personalstats"].get("energydrinkused", 0),
                "refills": report["personalstats"].get("refills", 0),
                "attackswon": report["personalstats"].get("attackswon", 0),
                "attackslost": report["personalstats"].get("attackslost", 0),
                "attacksdraw": report["personalstats"].get("attacksdraw", 0),
                "attacksassisted": report["personalstats"].get("attacksassisted", 0),
                "jobpointsused": report["personalstats"].get("jobpointsused", 0),
                "estimated_medical_cooldown": 0,  # Initialize cooldowns
                "estimated_booster_cooldown": 0,
                "estimated_rev_percentage": 100  # Starting value for revive chance
            }
            logging.info(f"Report successfully retrieved for user {user_id}.")
            user_name = await user_fetcher.get_user_name(user_id)  # Fetch the username
            print(f"Initial values set for {user_name} {user_id}: {initial_values[user_id]}")  # Debug print
            initial_display = "\n".join([f"{field['name']}: 0" if field['key'] != "estimated_rev_percentage" else f"{field['name']}: 100%" for field in field_config])
            embed.add_field(name=f"{user_name} [{user_id}]", value=initial_display, inline=False)
        else:
            logging.error(f"No report received or 'personalstats' missing for user {user_id}. Full response: {report}")

        message = await interaction.channel.send(embed=embed)
        warpanel_messages[user_id] = message

    warpanel_task.start()

@tasks.loop(minutes=5)
async def warpanel_task():
    global warpanel_ids
    global last_pull_time

    current_time = time.time()
    elapsed_time_minutes = (current_time - last_pull_time) / 60  # Convert elapsed time to minutes
    last_pull_time = current_time

    # Define the energy gain for each job type
    job_energy_gain = {
        "Farm": 7,  
        "Restaurant": 3,  
        "Candle Shop": 5,  
        "Pub": 3,  
        "Game Shop": 5,  
        "Furniture Store": 3  
    }


    async def fetch_user_stats(user_id):
        api_url = f"https://api.torn.com/user/{user_id}?selections=personalstats&key={await key_rotator.get_key()}"
        
        async with aiohttp.ClientSession() as session:
            retries = 3
            for attempt in range(retries):
                try:
                    async with session.get(api_url) as api_response:
                        if api_response.status != 200:
                            raise Exception(f"API request failed with status {api_response.status}")

                        report = await api_response.json()
                        return report
                
                except Exception as e:
                    logging.error(f"Attempt {attempt + 1} for user {user_id} failed: {e}")
                    if attempt + 1 == retries:
                        logging.error(f"An error has occurred after {retries} attempts for user {user_id}: {e}")

    tasks = [fetch_user_stats(user_id) for user_id in warpanel_ids]
    reports = await asyncio.gather(*tasks)

    for user_id, report in zip(warpanel_ids, reports):
        if report and "personalstats" in report:
            logging.info(f"Processing report for user {user_id}")
            
            current_values = {
                "medicalitemsused": report["personalstats"].get("medicalitemsused", 0),
                "revivesreceived": report["personalstats"].get("revivesreceived", 0),
                "xantaken": report["personalstats"].get("xantaken", 0),
                "victaken": report["personalstats"].get("victaken", 0),
                "overdosed": report["personalstats"].get("overdosed", 0),
                "energydrinkused": report["personalstats"].get("energydrinkused", 0),
                "refills": report["personalstats"].get("refills", 0),
                "attackswon": report["personalstats"].get("attackswon", 0),
                "attackslost": report["personalstats"].get("attackslost", 0),
                "attacksdraw": report["personalstats"].get("attacksdraw", 0),
                "attacksassisted": report["personalstats"].get("attacksassisted", 0),
                "jobpointsused": report["personalstats"].get("jobpointsused", 0)
            }

            # Initialize initial values to 0 for cooldowns
            if user_id not in initial_values:
                initial_values[user_id] = {
                    "estimated_medical_cooldown": 0,
                    "estimated_booster_cooldown": 0,
                    "medicalitemsused": current_values["medicalitemsused"],
                    "energydrinkused": current_values["energydrinkused"],
                    
                }

            # Initialize last_state for the user
            if user_id not in last_state:
                last_state[user_id] = {
                    "medicalitemsused": current_values["medicalitemsused"],
                    "energydrinkused": current_values["energydrinkused"],
                }

            # Calculate the difference between the current state and the last state
            new_medical_items = current_values["medicalitemsused"] - last_state[user_id]["medicalitemsused"]
            new_energy_drinks = current_values["energydrinkused"] - last_state[user_id]["energydrinkused"]

            # Calculate the changes since the last check
            changes = {key: current_values[key] - initial_values[user_id].get(key, 0) for key in current_values}

            # Subtract elapsed time to decrease the cooldowns
            estimated_medical_cooldown_minutes = max(0, initial_values[user_id]["estimated_medical_cooldown"] - elapsed_time_minutes)
            estimated_booster_cooldown_minutes = max(0, initial_values[user_id]["estimated_booster_cooldown"] - elapsed_time_minutes)

            # Only add cooldown if new items were used
            if new_medical_items > 0:
                estimated_medical_cooldown_minutes += new_medical_items * 30  # 30 minutes per medical item

            if new_energy_drinks > 0:
                estimated_booster_cooldown_minutes += new_energy_drinks * 120  # 120 minutes (2 hours) per energy drink

            # Cap the cooldowns at their respective maximums
            max_medical_cooldown_minutes = 9 * 60  # 9 hours in minutes
            max_booster_cooldown_minutes = 48 * 60  # 48 hours in minutes

            estimated_medical_cooldown_minutes = min(estimated_medical_cooldown_minutes, max_medical_cooldown_minutes)
            estimated_booster_cooldown_minutes = min(estimated_booster_cooldown_minutes, max_booster_cooldown_minutes)

            # Convert cooldowns from minutes to hours
            estimated_medical_cooldown_hours = estimated_medical_cooldown_minutes / 60
            estimated_booster_cooldown_hours = estimated_booster_cooldown_minutes / 60

            # Update initial values with the new cooldown estimates
            initial_values[user_id]["estimated_medical_cooldown"] = estimated_medical_cooldown_minutes
            initial_values[user_id]["estimated_booster_cooldown"] = estimated_booster_cooldown_minutes

            # Update the last state to the current state
            last_state[user_id]["medicalitemsused"] = current_values["medicalitemsused"]
            last_state[user_id]["energydrinkused"] = current_values["energydrinkused"]

            # Ensure these keys are in changes and converted to hours
            changes["estimated_medical_cooldown"] = estimated_medical_cooldown_hours
            changes["estimated_booster_cooldown"] = estimated_booster_cooldown_hours


            # Calculate the estimated revive chance
            revives_received_change = changes["revivesreceived"]
            initial_rev_percentage = 100
            estimated_rev_percentage = max(0, initial_rev_percentage - (revives_received_change * 4))
            changes["estimated_rev_percentage"] = estimated_rev_percentage

            # Initialize total_energy_used to avoid UnboundLocalError
            total_energy_used = 0

            # Check if jobpointsused is greater than 0
            if changes["jobpointsused"] > 0:
                profile_api_url = f"https://api.torn.com/user/{user_id}?selections=profile&key={await key_rotator.get_key()}"
                async with aiohttp.ClientSession() as session:
                    try:
                        async with session.get(profile_api_url) as api_response:
                            if api_response.status != 200:
                                raise Exception(f"API request failed with status {api_response.status}")

                            profile_data = await api_response.json()
                            
                            # Extract the job type from icon27
                            job_icon = profile_data.get("basicicons", {}).get("icon27", "")
                            job_types = ["Farm", "Restaurant", "Candle Shop", "Pub", "Game Shop", "Furniture Store"]

                            # Check if the job type is one of the specified types
                            for job_type in job_types:
                                if job_type in job_icon:
                                    energy_per_point = job_energy_gain[job_type]
                                    energy_gained_job = changes["jobpointsused"] * energy_per_point
                                    changes["energy_gained_job"] = energy_gained_job
                                    break

                    except Exception as e:
                        logging.error(f"An error has occurred while fetching profile data for user {user_id}: {e}")

            # Calculate energy gained from xanax taken
            energy_gained_xan = changes["xantaken"] * 250
            changes["energy_gained_xan"] = energy_gained_xan

            # Calculate energy gained from refills used
            energy_gained_refills = changes["refills"] * 150
            changes["energy_gained_refills"] = energy_gained_refills

            # Calculate energy gained from energy drinks used (average energy per drink)
            average_energy_per_drink = 30
            energy_gained_drinks = changes["energydrinkused"] * average_energy_per_drink
            changes["energy_gained_drinks"] = energy_gained_drinks

            # Calculate total energy used from attacks
            total_energy_used = 25 * (
                changes["attackswon"] + 
                changes["attackslost"] + 
                changes["attacksdraw"] + 
                changes["attacksassisted"]
            )
            changes["total_energy_used"] = total_energy_used

            # Calculate total energy
            total_energy = (
                changes.get("energy_gained_drinks", 0) +
                changes.get("energy_gained_xan", 0) +
                changes.get("energy_gained_refills", 0) +
                changes.get("energy_gained_job", 0) +
                1000
            )

            # If an overdose occurred, reset energy_remaining to 0
            if changes["overdosed"] > 0:
                energy_remaining = 0

            else:
                # Calculate energy remaining
                energy_remaining = min(total_energy - total_energy_used, 1000)

            changes["energy_remaining"] = energy_remaining

            # Format the value for the embed, ensuring proper formatting
            field_value = "\n".join([
                f"{field['name']}: {changes['estimated_medical_cooldown']:.2f}" if field['key'] == 'estimated_medical_cooldown'
                else f"{field['name']}: {changes['estimated_booster_cooldown']:.2f}" if field['key'] == 'estimated_booster_cooldown'
                else f"{field['name']}: {int(changes[field['key']])}" if field['key'] == 'energy_remaining'
                else f"{field['name']}: {changes['estimated_rev_percentage']}%" if field['key'] == 'estimated_rev_percentage'
                else f"{field['name']}: +{int(changes[field['key']])}" if changes[field['key']] > 0
                else f"{field['name']}: {int(changes[field['key']])}"
                for field in field_config if field['key'] in changes
            ])

            # Create and update the embed
            user_name = await user_fetcher.get_user_name(user_id)  # Fetch the username
            new_embed = discord.Embed(title=f"War Panel • {user_name} [{user_id}]", color=0xff0000)
            new_embed.add_field(name="", value=field_value, inline=False)
            new_embed.set_footer(text="Updates every 5 minutes")

            await asyncio.sleep(5) #add a 5s delay before updating embeds for discord rate limits
            await warpanel_messages[user_id].edit(embed=new_embed)

        else:
            logging.error(f"No report received or 'personalstats' missing for user {user_id}. Full response: {report}")'''
        
##################################################### Stop War Panel ##########################################################
'''@client.tree.command(name="stopwarpanel", description="Stops updating IDs for the War Panel")
async def stopwarpanel(interaction: discord.Interaction):  # Changed from stopstalking to stopwarpanel
    
    global warpanel_ids
    global warpanel_messages

    # Stop the task if running
    if warpanel_task.is_running():
        warpanel_task.stop()
        logging.info("War panel task has been stopped.")
    else:
        logging.warning("War panel task was not running.")

    # Clear the warpanel IDs list
    warpanel_ids = []

    # Delete the embeds that were being updated
    for user_id, message in warpanel_messages.items():
        try:
            await message.delete()
            logging.info(f"Deleted embed for user {user_id}.")
        except Exception as e:
            logging.error(f"Failed to delete embed for user {user_id}: {e}")

    # Clear the warpanel_messages dictionary
    warpanel_messages.clear()

    # Ensure the task has stopped
    if not warpanel_task.is_running():
        await interaction.response.send_message("War Panel Updating Stopped and Embeds Deleted")
        logging.info("War panel task stopped successfully and embeds deleted.")
    else:
        # Add a small delay to ensure the task is fully stopped before checking again
        await asyncio.sleep(1)
        if not warpanel_task.is_running():
            await interaction.response.send_message("War Panel Updating Stopped and Embeds Deleted")
            logging.info("War panel task stopped successfully after delay and embeds deleted.")
        else:
            await interaction.response.send_message("War Panel Updating Stopped and Embeds Deleted")
            logging.error("Failed to stop the war panel task after delay.")'''
