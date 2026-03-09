import discord
from discord.ext import commands, tasks
from discord import app_commands, ui
from discord.ui import Select, View
from discord.ext.commands import BucketType
from discord.ui import Button, View
import requests
import logging
import pandas as pd
import os
import json
import time
from datetime import datetime, date, timedelta, timezone
from io import BytesIO
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from PIL import Image
import traceback
import typing
from tabulate import tabulate
import aiohttp
import itertools
import asyncio
import openpyxl
from openpyxl import load_workbook, Workbook
import re
import xlsxwriter
import io
from discord import  File
from dotenv import load_dotenv
from help_ticket_guide import HelpTicketGuideView, FAQGuideView
from collections import defaultdict, deque
from difflib import get_close_matches
import random
import collections
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import pytz
import html
from typing import Dict, Optional

###################################### COMMAND INFO AND SEARCH CODES #########################################

#   SC = Search Code
#   Version 11.1

####################################################################################################################

logging.basicConfig(level=logging.INFO)

# setup discord
intents = discord.Intents.default()
intents.members = True
intents.message_content = True  # Ensure message content is received

client = commands.Bot(command_prefix='~', intents=intents)


@client.event
async def on_ready():
    """Called when the bot has successfully connected to Discord"""
    print(f'Bot connected as {client.user.name} (ID: {client.user.id})')
    
    # Initialize commands with better error logging
    try:
        print("Attempting to sync commands...")
        synced = await client.tree.sync()
        print(f"Successfully synced {len(synced)} command(s): {', '.join([cmd.name for cmd in synced])}")
    except Exception as e:
        print(f"Failed to sync commands: {str(e)}")
        import traceback
        traceback.print_exc()

    # Start the update loop
    if not check_for_updates.is_running():
        check_for_updates.start()

################################################ Config ################################################

# Basic configuration
LXC6_USER_ID = "user_id"  # Replace with your user ID for permissions
company_thread_id = "company_id"  # Replace with actual company recruitment thread ID
default_check_interval = 2  # minutes
max_tracked_authors = 10  # Store last 10 authors

################################################ [SC0] API Key Rotation Class ################################################
plunder_api_key = "api_key"
test_api_key = "api_key"

################################################ Get User ID and Name ################################################

class UserProfileFetcher:
    def __init__(self):
        self.username_cache = {}

    async def get_user_name(self, userid):
        if userid in self.username_cache:
            return self.username_cache[userid]

        try:
            profile_info_api = f"https://api.torn.com/user/{userid}?selections=profile&key=api_key"
            async with aiohttp.ClientSession() as session:
                async with session.get(profile_info_api) as profile_info_response:
                    if profile_info_response.status == 200:
                        profile_info = await profile_info_response.json()
                        name = profile_info["name"]
                        self.username_cache[userid] = name
                        return name
                    else:
                        print(f"Failed to retrieve profile info. Status code: {profile_info_response.status}")
                        return None
        except Exception as e:
            print(f"An error occurred: {e}")
            return None

user_fetcher = UserProfileFetcher()


####################### [SC] Company Reminders #############################################
@client.tree.command(name="startcompanyreminders")

@app_commands.describe(day="Stats to choose from")
@app_commands.choices(day=[
    discord.app_commands.Choice(name="Monday", value="monday"),
    discord.app_commands.Choice(name="Tuesday", value="tuesday"),
    discord.app_commands.Choice(name="Wednesday", value="wednesday"),                   
    discord.app_commands.Choice(name="Thursday", value="thursday"),                  
    discord.app_commands.Choice(name="Friday", value="friday"),                    
    discord.app_commands.Choice(name="Saturday", value="saturday"),                     
    discord.app_commands.Choice(name="Sunday", value="sunday"),
                    
])

async def startcompanyreminders(interaction: discord.Interaction, reminder_time: str, day: discord.app_commands.Choice[str]):

    uppercase_day = day.value.capitalize()
    await interaction.response.send_message(f"You have scheduled company reminders for {reminder_time} every {uppercase_day}.")

    user = interaction.user
    formatted_day = day.value


    # Validate the day
    valid_days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

    

    if formatted_day not in valid_days:
        await interaction.followup.send(f"Error: '{day}' is not a valid day. Please provide a valid day of the week.")
        return

    async def send_company_message():

        if user:
            
            await user.send("[Send Company Rehab Newsletter](https://www.torn.com/companies.php?step=newsletter)\n\n")
            
            await user.send("Hey All,\n"
                            
                            "This is your weekly Rehab Reminder:\n"
                            
                            "Please Rehab if you are at -15 or higher.")


        else:
            print(f"User {user} not found")

    
    def job():
        asyncio.run_coroutine_threadsafe(send_company_message(), client.loop)

    # Schedule the job dynamically
    getattr(schedule.every(), formatted_day).at(reminder_time).do(job)

    async def start_scheduler():
        while True:
            schedule.run_pending()
            await asyncio.sleep(1)

    # Start the scheduler
    client.loop.create_task(start_scheduler())

####################### [SC] Company Trains Contract #############################################
active_contracts = {}
CONTRACTS_FILE = 'active_contracts.json'

def save_contracts():
    try:
        with open(CONTRACTS_FILE, 'w') as f:
            serializable_contracts = {
                contract_id: {
                    **contract_data,
                    'start_timestamp': int(contract_data['start_timestamp']),
                    'last_update_timestamp': int(contract_data['last_update_timestamp']),
                    'initial_train_count': contract_data['initial_train_count'],
                    'last_known_trains': contract_data['last_known_trains'],
                    # Explicitly keep sensitive data like API key
                    'api_key': contract_data.get('api_key', ''),
                    'user_name': contract_data.get('user_name', '')
                }
                for contract_id, contract_data in active_contracts.items()
            }
            json.dump(serializable_contracts, f, indent=4)
        print("Contracts saved successfully")
    except Exception as e:
        print(f"Error saving contracts: {str(e)}")

def load_contracts():
    global active_contracts
    try:
        if os.path.exists(CONTRACTS_FILE):
            with open(CONTRACTS_FILE, 'r') as f:
                loaded_contracts = json.load(f)
            
            # Updated required fields to include new fields
            required_fields = [
                'channel_id', 'message_id', 'customer_torn_id', 
                'customer_discord_id', 'qty_trains_to_buy', 
                'contract_type', 'price', 'start_timestamp',
                'initial_train_count', 'api_key', 'user_name'
            ]
            
            for contract_id, contract_data in loaded_contracts.items():
                if not all(field in contract_data for field in required_fields):
                    print(f"Skipping invalid contract {contract_id}")
                    continue
                
                # Initialize new fields if not present
                contract_data.setdefault('last_known_trains', 0)
                contract_data.setdefault('last_update_timestamp', contract_data['start_timestamp'])
                contract_data.setdefault('status', 'active')
            
            active_contracts.update(loaded_contracts)
            print(f"Loaded {len(active_contracts)} active contracts")
    except Exception as e:
        print(f"Error loading contracts: {str(e)}")


async def send_completion_dm(contract_data):
    try:
        user = await client.fetch_user(int(contract_data['customer_discord_id']))
        trains_received = contract_data.get('last_known_trains', 0)
        total_cost = contract_data['price'] * trains_received
        
        embed = discord.Embed(
            title="Train Contract Completed",
            description="Your train contract has been completed!",
            color=discord.Color.green()
        )
        embed.add_field(name="Total Trains", value=trains_received, inline=True)
        embed.add_field(name="Price Per Train", value=f"${contract_data['price']:,}", inline=True)
        embed.add_field(name="Total Cost", value=f"${total_cost:,}", inline=True)
        
        await user.send(embed=embed)
    except Exception as e:
        print(f"Error sending completion DM: {str(e)}")

async def send_renewal_dm(contract_data):
    try:
        user = await client.fetch_user(int(contract_data['customer_discord_id']))
        embed = discord.Embed(
            title="Train Contract Renewed",
            description="Your recurring train contract has been renewed!",
            color=discord.Color.blue()
        )
        embed.add_field(name="Trains Ordered", value=contract_data['qty_trains_to_buy'], inline=True)
        embed.add_field(name="Price Per Train", value=f"${contract_data['price']:,}", inline=True)
        contract_data['last_known_trains'] = 0  # Reset train count for new contract period
        contract_data['last_train_timestamp'] = int(datetime.now().timestamp())  # Reset timestamp
        
        await user.send(embed=embed)
    except Exception as e:
        print(f"Error sending renewal DM: {str(e)}")

@client.tree.command(name="restore_contracts", description="Manually restore previously saved contracts")
@app_commands.checks.has_permissions(administrator=True)
async def restore_contracts(interaction: discord.Interaction):
    await interaction.response.send_message("Refreshing Company Contract panel...", ephemeral=True)
    await interaction.channel.purge()  # Clear all messages previously in the channel

    try:
        if not os.path.exists(CONTRACTS_FILE):
            await interaction.followup.send("No saved contracts file found.", ephemeral=True)
            return
        
        with open(CONTRACTS_FILE, 'r') as f:
            loaded_contracts = json.load(f)
        
        restored_contracts, failed_contracts, unrestorable_contracts = 0, 0, []
        
        for contract_id, contract_data in loaded_contracts.items():
            try:
                required_fields = [
                    'channel_id', 'message_id', 'customer_torn_id', 
                    'customer_discord_id', 'qty_trains_to_buy', 
                    'contract_type', 'price', 'start_timestamp',
                    'last_known_trains', 'last_train_timestamp'  # Ensure last_train_timestamp is included
                ]
                
                if not all(field in contract_data for field in required_fields):
                    unrestorable_contracts.append(contract_id)
                    failed_contracts += 1
                    continue
                
                # Get the channel and message where the contract was
                channel = client.get_channel(contract_data['channel_id'])
                if not channel:
                    unrestorable_contracts.append(contract_id)
                    failed_contracts += 1
                    continue
                
                try:
                    message = await channel.fetch_message(contract_data['message_id'])
                except discord.NotFound:
                    message = None
                
                # Restore the last known state
                trains_received = contract_data.get('last_known_trains', 0)
                last_train_timestamp = contract_data.get('last_train_timestamp', contract_data['start_timestamp'])
                print(f"Restored contract {contract_id} with {trains_received} trains, last_train_timestamp: {last_train_timestamp}")

                # Skip fetching logs here, we'll handle it in update_contracts after restore
                contract_start_time = datetime.fromtimestamp(contract_data['start_timestamp'], tz=timezone.utc)
                
                if not message:
                    embed = discord.Embed(
                        title="Restored Train Contract Status",
                        description=f"Contract for: <@{contract_data['customer_discord_id']}>",
                        color=discord.Color.green(),
                        timestamp=datetime.now()
                    )
                    
                    embed.add_field(name="Torn ID", value=contract_data['customer_torn_id'], inline=True)
                    embed.add_field(name="Contract Type", value=contract_data['contract_type'], inline=True)
                    embed.add_field(name="Price/Train", value=f"{contract_data['price']:,}", inline=True)
                    embed.add_field(name="Trains Ordered", value=contract_data['qty_trains_to_buy'], inline=True)
                    embed.add_field(name="Trains Received", value=trains_received, inline=True)
                    embed.add_field(name="Remaining", value=max(0, contract_data['qty_trains_to_buy'] - trains_received), inline=True)
                    embed.add_field(name="Contract Started", value=contract_start_time.strftime("%Y-%m-%d %H:%M GMT"), inline=False)
                    
                    message = await channel.send(embed=embed)
                    contract_data['message_id'] = message.id
                
                # At this point, we've restored the contract. Now update the embed to reflect changes.
                # Make sure the contract data is up to date and send a new embed if necessary.
                embed = discord.Embed(
                    title="Restored Train Contract Status",
                    description=f"Contract for: <@{contract_data['customer_discord_id']}>",
                    color=discord.Color.green(),
                    timestamp=datetime.now()
                )
                
                embed.add_field(name="Torn ID", value=contract_data['customer_torn_id'], inline=True)
                embed.add_field(name="Contract Type", value=contract_data['contract_type'], inline=True)
                embed.add_field(name="Price/Train", value=f"{contract_data['price']:,}", inline=True)
                embed.add_field(name="Trains Ordered", value=contract_data['qty_trains_to_buy'], inline=True)
                embed.add_field(name="Trains Received", value=contract_data['last_known_trains'], inline=True)  # Updated field
                embed.add_field(name="Remaining", value=max(0, contract_data['qty_trains_to_buy'] - contract_data['last_known_trains']), inline=True)
                embed.add_field(name="Contract Started", value=contract_start_time.strftime("%Y-%m-%d %H:%M GMT"), inline=False)

                # If message exists, edit it with the updated embed
                await message.edit(embed=embed)

                active_contracts[contract_id] = contract_data
                restored_contracts += 1
            
            except Exception as e:
                print(f"Error restoring contract {contract_id}: {str(e)}")
                unrestorable_contracts.append(contract_id)
                failed_contracts += 1
        
        # Save the contracts after restoration is complete
        save_contracts()

        # Report restoration status
        report = f"Restoration Complete:\n"
        report += f"✅ Successfully Restored: {restored_contracts} contracts\n"
        report += f"❌ Failed to Restore: {failed_contracts} contracts\n"
        
        if unrestorable_contracts:
            report += "\nUnrestorable Contract IDs:\n"
            report += "\n".join(unrestorable_contracts)
        
        await interaction.followup.send(report, ephemeral=True)

        # Start the update task after the restore process completes
        if active_contracts and not update_contracts.is_running():
            update_contracts.start()
            print("Update task started after restore!")

    except Exception as e:
        await interaction.followup.send(f"Error during contract restoration: {str(e)}", ephemeral=True)
        print(f"Contract restoration error: {str(e)}")

# Ensure the update_contracts task handles failed contracts properly
@tasks.loop(minutes=1)  # Updated to hourly as per previous discussion
async def update_contracts():
    print("Updating contract embeds...")

    for contract_id, contract_data in list(active_contracts.items()):
        try:
            # Validate channel and message existence
            channel = client.get_channel(contract_data['channel_id'])
            if not channel:
                continue

            try:
                message = await channel.fetch_message(contract_data['message_id'])
            except discord.NotFound:
                continue

            # Fetch current train count using personal stats API
            try:
                response = requests.get(
                    f"https://api.torn.com/v2/user/personalstats?stat=trainsreceived&key={contract_data['api_key']}",
                    timeout=10
                )

                if response.status_code != 200:
                    print(f"Failed to retrieve train count for contract {contract_id}")
                    continue

                current_train_count = response.json().get('personalstats', {}).get('jobs', {}).get('trains_received', 0)

            except Exception as e:
                print(f"Error retrieving train count for contract {contract_id}: {str(e)}")
                continue

            # Calculate trains received since contract start
            initial_train_count = contract_data['initial_train_count']
            trains_received = max(0, current_train_count - initial_train_count)

            # Update contract data first
            contract_data.update({
                'last_known_trains': trains_received,
                'last_update_timestamp': int(datetime.now().timestamp())
            })

            # Then check and send DM
            if trains_received >= contract_data['qty_trains_to_buy'] and contract_data['status'] == 'active':
                contract_data['status'] = 'completed'
                await send_completion_dm(contract_data)


            # Create updated embed
            embed = discord.Embed(
                title="Train Contract Status",
                description=f"Contract for: <@{contract_data['customer_discord_id']}>",
                color=discord.Color.blue(),
                timestamp=datetime.now()
            )

            embed.add_field(name="Torn Name", value=contract_data['user_name'], inline=True)
            embed.add_field(name="Torn ID", value=contract_data['customer_torn_id'], inline=True)
            embed.add_field(name="Contract Type", value=contract_data['contract_type'], inline=True)
            embed.add_field(name="Price/Train", value=f"{contract_data['price']:,}", inline=True)
            embed.add_field(name="Trains Ordered", value=contract_data['qty_trains_to_buy'], inline=True)
            embed.add_field(name="Trains Received", value=trains_received, inline=True)
            embed.add_field(name="Remaining", value=max(0, contract_data['qty_trains_to_buy'] - trains_received), inline=True)

            # Use last update timestamp in footer
            last_update = datetime.fromtimestamp(contract_data['last_update_timestamp']).strftime("%Y-%m-%d %H:%M:%S")
            embed.set_footer(text=f"Initial Train Count: {initial_train_count} | Last Updated: {last_update}")

            # Edit message with updated embed
            await message.edit(embed=embed)

            # Save updated contracts
            save_contracts()

        except Exception as e:
            print(f"Error updating contract {contract_id}: {str(e)}")



def validate_api_key(api_key):
    """
    Validate the Torn API key and return user information
    
    Returns:
    - dict with user info if valid
    - None if invalid
    """
    try:
        # Validate basic user info
        response = requests.get(
            f"https://api.torn.com/v2/user?selections=basic&key={api_key}", 
            timeout=10
        )
        
        if response.status_code != 200:
            return None
        
        user_data = response.json()
        
        # Return user info dictionary
        return {
            'name': user_data.get('name', 'Unknown'),
            'player_id': user_data.get('player_id'),
            'api_key': api_key
        }
    except Exception as e:
        print(f"API key validation error: {str(e)}")
        return None

@client.tree.command(name="setupcontract", description="Sets up a contract to buy/sell trains")
@app_commands.describe(
    recurring_contract="Please select if you would like the contract to recur",
    qty_trains_to_buy="Quantity of trains to buy",
    customer_discord_id="Discord ID of the customer",
    price="Cost per Train",
    api_key="Your Torn API Key"
)
@app_commands.choices(
    recurring_contract=[
        discord.app_commands.Choice(name="Recurring", value="recurringContract"),
        discord.app_commands.Choice(name="NonRecurring", value="nonRecurringContract")
    ],
    price=[
        discord.app_commands.Choice(name="400K", value=400000),
        discord.app_commands.Choice(name="450K", value=450000),
        discord.app_commands.Choice(name="500K", value=500000),
        discord.app_commands.Choice(name="550K", value=550000),
        discord.app_commands.Choice(name="600K", value=600000)
    ]
)
async def setupcontract(
    interaction: discord.Interaction,
    qty_trains_to_buy: int,
    customer_discord_id: str,
    recurring_contract: discord.app_commands.Choice[str],
    price: discord.app_commands.Choice[int],
    api_key: str
):
    # Change from defer to send initial response as non-ephemeral
    await interaction.response.defer()
    
    # Validate API key and get user info
    user_info = validate_api_key(api_key)
    if not user_info:
        await interaction.followup.send("Invalid Torn API key. Please check and try again.", ephemeral=True)
        return
    
    if qty_trains_to_buy <= 0:
        await interaction.followup.send("Quantity of trains must be positive.", ephemeral=True)
        return
    
    # Get initial train count
    try:
        response = requests.get(
            f"https://api.torn.com/v2/user/personalstats?stat=trainsreceived&key={api_key}", 
            timeout=10
        )
        if response.status_code != 200:
            await interaction.followup.send("Failed to retrieve initial train count.", ephemeral=True)
            return

        initial_train_count = response.json().get('personalstats', {}).get('jobs', {}).get('trains_received', 0)
    except Exception as e:
        await interaction.followup.send(f"Error retrieving train count: {str(e)}", ephemeral=True)
        return

    
    starting_timestamp = int(datetime.now().timestamp())
    contract_start_time = datetime.fromtimestamp(starting_timestamp, tz=timezone.utc)

    embed = discord.Embed(
        title="Train Contract Status",
        description=f"Contract for: <@{customer_discord_id}>",
        color=discord.Color.blue(),
        timestamp=datetime.now()
    )
    
    embed.add_field(name="Torn Name", value=user_info['name'], inline=True)
    embed.add_field(name="Torn ID", value=user_info['player_id'], inline=True)
    embed.add_field(name="Contract Type", value=recurring_contract.name, inline=True)
    embed.add_field(name="Price/Train", value=f"{price.value:,}", inline=True)
    embed.add_field(name="Trains Ordered", value=qty_trains_to_buy, inline=True)
    embed.add_field(name="Trains Received", value="0", inline=True)
    embed.add_field(name="Remaining", value=qty_trains_to_buy, inline=True)
    embed.add_field(name="Contract Started", value=contract_start_time.strftime("%Y-%m-%d %H:%M GMT"), inline=False)
    
    # Add footer with initial stats
    embed.set_footer(text=f"Initial Train Count: {initial_train_count} | Last Updated: Just Now")
    
    try:
        # Send the main contract embed as non-ephemeral
        message = await interaction.followup.send(embed=embed)
        
        contract_id = f"{user_info['player_id']}_{starting_timestamp}"
        active_contracts[contract_id] = {
            'channel_id': interaction.channel_id,
            'message_id': message.id,
            'customer_torn_id': user_info['player_id'],
            'customer_discord_id': customer_discord_id,
            'qty_trains_to_buy': qty_trains_to_buy,
            'contract_type': recurring_contract.name,
            'price': price.value,
            'start_timestamp': starting_timestamp,
            'initial_train_count': initial_train_count,
            'last_known_trains': 0,
            'status': 'active',
            'last_update_timestamp': starting_timestamp,
            'user_name': user_info['name'],
            'api_key': user_info['api_key']
        }
        
        save_contracts()
        
        if not update_contracts.is_running():
            update_contracts.start()
        
        # Confirmation message remains ephemeral
        await interaction.followup.send(
            f"Contract setup complete for {user_info['name']} [{user_info['player_id']}]", 
            ephemeral=True
        )
    
    except Exception as e:
        print(f"Error creating contract: {str(e)}")
        await interaction.followup.send("Failed to create contract.", ephemeral=True)
        
        
###################################################################################################################################

# Add these to your existing config section
company_tracked_authors = deque(maxlen=max_tracked_authors)  # Store last 10 company author IDs
company_tracking_status = {
    "enabled": False,
    "last_check_time": None,
    "last_post_time": None,
    "interval_minutes": default_check_interval,
    "target_channels": {}  # guild_id -> channel_id mapping
}

@tasks.loop(minutes=default_check_interval)
async def check_company_recruitment_thread():
    """Background task that checks for new posts in the company recruitment thread"""
    
    if not company_tracking_status["enabled"] or not company_tracking_status["target_channels"]:
        return
    
    try:
        # Update last check time
        company_tracking_status["last_check_time"] = int(time.time())
        
        # Fetch thread data from API
        thread_url = f"https://api.torn.com/v2/forum/{company_thread_id}/thread?key={plunder_api_key}"
        response = requests.get(thread_url)
        
        if response.status_code != 200:
            print(f"Error fetching company thread data: {response.status_code}")
            return
        
        thread_data = json.loads(response.text)
        
        # Extract the latest poster info
        if "thread" in thread_data and "last_poster" in thread_data["thread"]:
            
            author = thread_data["thread"]["last_poster"]
            author_id = author["id"]
            author_name = author["username"]
            last_post_time = thread_data["thread"]["last_post_time"]

            # Create URLs for profile and messaging
            msg_url = f"https://www.torn.com/messages.php#/p=compose&XID={author_id}"
            dm_url = f"https://www.torn.com/profiles.php?XID={author_id}"

            print(f"Company Post - User: {author_name} [{author_id}] "
                  f"Last Post Time: {last_post_time}")
            
            # Skip if we've seen this post before or this author is already tracked
            if company_tracking_status["last_post_time"] == last_post_time:
                print(f"No new company posts since last check.")
                return
                
            if author_id in company_tracked_authors:
                print(f"Author {author_name} [{author_id}] already processed recently. Updating last post time only.")
                company_tracking_status["last_post_time"] = last_post_time
                return
            
            # Update tracking info
            company_tracked_authors.append(author_id)
            company_tracking_status["last_post_time"] = last_post_time
            
            print(f"New company post detected! Author: {author_name} [{author_id}], Time: {last_post_time}")
            
            # Create a message for each configured channel
            for guild_id, channel_id in company_tracking_status["target_channels"].items():
                try:
                    guild = client.get_guild(int(guild_id))
                    if not guild:
                        print(f"Guild {guild_id} not found")
                        continue
                        
                    channel = guild.get_channel(int(channel_id))
                    if not channel:
                        print(f"Channel {channel_id} not found in guild {guild_id}")
                        continue
                    
                    print(f"Sending company post to channel {channel.name} in {guild.name}")
                    
                    # Create a view with just the "Dibs on Recruit" button
                    dibs_view = View(timeout=None)
                    
                    # Dibs button (blue)
                    dibs_button = Button(label="Dibs on Recruit", style=discord.ButtonStyle.primary)
                    
                    # Company forum URL
                    company_forum_url = f"https://www.torn.com/forums.php#/p=threads&f=41&t={company_thread_id}"
                    
                    # Send announcement message
                    announcement_message = await channel.send(
                        f"🏢 **[New Post in Company Recruitment Forum]({company_forum_url})**\n"
                        f"**[{author_name}]({dm_url})** [{author_id}] is looking for a new company!"
                    )
                    
                    async def dibs_callback(interaction):
                        # Create embed with contact options
                        embed = discord.Embed(
                            description=f"📩 [Send {author_name} a mail]({msg_url})\n"
                                       f"💬 [DM {author_name}]({dm_url})",
                            color=discord.Color.blue()
                        )

                        # Send public message about who's recruiting
                        await interaction.response.send_message(
                            f"✅ **{interaction.user.display_name}** has called dibs on recruiting **[{author_name}]({dm_url})** [{author_id}]!",
                            embed=embed)
                        
                        # Delete the original announcement
                        await announcement_message.delete()
                    
                    # Set button callback
                    dibs_button.callback = dibs_callback
                    
                    # Add button to the view
                    dibs_view.add_item(dibs_button)
                    
                    # Attach the view to the announcement message
                    await announcement_message.edit(view=dibs_view)
                        
                except Exception as e:
                    print(f"Error processing company post for guild {guild_id}, channel {channel_id}: {e}")
    
    except Exception as e:
        print(f"Error in check_company_recruitment_thread task: {e}")

@client.tree.command(name="comp_recruit_mirror_enable", description="Enables company recruitment tracking in this channel")
async def company_recruitment_panel_enable(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)

    # Check permissions
    if interaction.user.id != BOT_USER_ID:
        await interaction.followup.send("❌ You do not have permission to use this command.", ephemeral=True)
        return
    
    # Always use the current channel
    target_channel = interaction.channel
    
    # Update target channels
    company_tracking_status["target_channels"][str(interaction.guild.id)] = target_channel.id
    
    # Enable tracking if not already enabled
    company_tracking_status["enabled"] = True
    
    # Start the background task if it's not running
    if not check_company_recruitment_thread.is_running():
        check_company_recruitment_thread.start()
    
    # Send confirmation message
    await interaction.followup.send(
        f"✅ Company recruitment thread tracking enabled!\n"
        f"📋 Target channel: {target_channel.mention}\n"
        f"⏱️ Check interval: {default_check_interval} minutes\n"
        f"🔍 Checking for the latest post now...",
        ephemeral=True
    )
    
    # Force processing of the latest post immediately
    try:
        # Fetch thread data from API
        thread_url = f"https://api.torn.com/v2/forum/{company_thread_id}/thread?key={api_key}"
        print(f"Fetching initial post from URL: {thread_url}")
        
        response = requests.get(thread_url)
        
        print(f"API Response Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"Error fetching company thread data: {response.status_code}")
            await interaction.followup.send(f"❌ Error fetching data from API: Status {response.status_code}", ephemeral=True)
            return
        
        # Log the raw response for debugging
        print(f"API Response: {response.text[:200]}...")  # Print first 200 chars
        
        thread_data = json.loads(response.text)
        
        # Check if the response has the expected structure
        if "thread" not in thread_data:
            print(f"Unexpected API response format. Missing 'thread' key. Got: {list(thread_data.keys())}")
            await interaction.followup.send("❌ Unexpected API response format. Check the logs.", ephemeral=True)
            return
            
        if "last_poster" not in thread_data["thread"]:
            print(f"Unexpected API response format. Missing 'last_poster' key. Got: {list(thread_data['thread'].keys())}")
            await interaction.followup.send("❌ Unexpected API response format. Check the logs.", ephemeral=True)
            return
        
        # Extract the latest poster info
        author = thread_data["thread"]["last_poster"]
        author_id = author["id"]
        author_name = author["username"]
        last_post_time = thread_data["thread"]["last_post_time"]

        # Create URLs for profile and messaging
        msg_url = f"https://www.torn.com/messages.php#/p=compose&XID={author_id}"
        dm_url = f"https://www.torn.com/profiles.php?XID={author_id}"

        print(f"Initial Company Post - User: {author_name} [{author_id}]")
        
        # Set as last processed post (to avoid duplicate processing)
        company_tracking_status["last_post_time"] = last_post_time
        
        # Add to tracked authors
        if author_id not in company_tracked_authors:
            company_tracked_authors.append(author_id)
        
        # Company forum URL
        company_forum_url = f"https://www.torn.com/forums.php#/p=threads&f=41&t={company_thread_id}"
        
        # Create a view with the "Dibs on Recruit" button
        dibs_view = View(timeout=None)
        dibs_button = Button(label="Dibs on Recruit", style=discord.ButtonStyle.primary)
        
        # Send announcement message
        announcement_message = await target_channel.send(
            f"🏢 **[New Post in Company Recruitment Forum]({company_forum_url})**\n"
            f"**[{author_name}]({dm_url})** [{author_id}] is looking for a new company!"
        )
        
        async def dibs_callback(btn_interaction):
            # Create embed with contact options
            embed = discord.Embed(
                description=f"📩 [Send {author_name} a mail]({msg_url})\n"
                           f"💬 [DM {author_name}]({dm_url})",
                color=discord.Color.blue()
            )

            # Send public message about who's recruiting
            await btn_interaction.response.send_message(
                f"✅ **{btn_interaction.user.display_name}** has called dibs on recruiting **[{author_name}]({dm_url})** [{author_id}]!",
                embed=embed)
            
            # Delete the original announcement
            await announcement_message.delete()
        
        # Set button callback and add to view
        dibs_button.callback = dibs_callback
        dibs_view.add_item(dibs_button)
        
        # Attach the view to the announcement message
        await announcement_message.edit(view=dibs_view)

    except Exception as e:
        print(f"Error processing initial company post: {e}")
        await interaction.followup.send("⚠️ There was an error processing the latest post. Will check again on next interval.", ephemeral=True)

@client.tree.command(name="comp_recruit_mirror_disable", description="Disables company recruitment tracking")
async def company_recruitment_panel_disable(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)

    # Check permissions
    if interaction.user.id != BOT_USER_ID:
        await interaction.followup.send("❌ You do not have permission to use this command.", ephemeral=True)
        return
    
    # Remove this guild from target channels
    if str(interaction.guild.id) in company_tracking_status["target_channels"]:
        del company_tracking_status["target_channels"][str(interaction.guild.id)]
    
    # If no more target channels, stop the task
    if not company_tracking_status["target_channels"]:
        company_tracking_status["enabled"] = False
        if check_company_recruitment_thread.is_running():
            check_company_recruitment_thread.cancel()
    
    await interaction.followup.send("✅ Company recruitment thread tracking disabled for this server.", ephemeral=True)

@client.tree.command(name="comp_recruit_mirror_status", description="Shows company recruitment tracking status")
async def company_recruitment_panel_status(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    
    # Check permissions
    if interaction.user.id != BOT_USER_ID:
        await interaction.followup.send("❌ You do not have permission to use this command.", ephemeral=True)
        return
    
    # Build status message
    status = "🟢 Enabled" if company_tracking_status["enabled"] else "🔴 Disabled"
    interval = f"{default_check_interval} minutes"
    
    last_check = "Never"
    if company_tracking_status["last_check_time"]:
        time_diff = int(time.time()) - company_tracking_status["last_check_time"]
        last_check = f"{time_diff // 60} minutes ago"
    
    last_post = "Never"
    if company_tracking_status["last_post_time"]:
        last_post_date = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(company_tracking_status["last_post_time"]))
        last_post = last_post_date
    
    # Get channel info for this guild
    channel_info = "None"
    if str(interaction.guild.id) in company_tracking_status["target_channels"]:
        channel_id = company_tracking_status["target_channels"][str(interaction.guild.id)]
        channel = interaction.guild.get_channel(channel_id)
        channel_info = channel.mention if channel else f"Unknown (ID: {channel_id})"
    
    # Get recent authors
    recent_authors = "None"
    if company_tracked_authors:
        recent_authors = ", ".join([f"{id}" for id in company_tracked_authors])
    
    embed = discord.Embed(
        title="Company Recruitment Thread Tracking Status",
        color=discord.Color.blue()
    )
    
    embed.add_field(name="Status", value=status, inline=True)
    embed.add_field(name="Check Interval", value=interval, inline=True)
    embed.add_field(name="Last Check", value=last_check, inline=True)
    embed.add_field(name="Last Post Time", value=last_post, inline=True)
    embed.add_field(name="Thread ID", value=company_thread_id, inline=True)
    embed.add_field(name="Target Channel", value=channel_info, inline=False)
    embed.add_field(name="Recently Processed Authors", value=f"```{recent_authors}```", inline=False)
    
    await interaction.followup.send(embed=embed, ephemeral=True)

# Add initialization for company tracking
async def setup_company_recruitment_tracking():
    """Initialize the company recruitment tracking system when the bot starts"""
    # Wait a bit to ensure the bot is fully connected
    await asyncio.sleep(10)
    
    # If tracking was enabled before restart, restart it
    if company_tracking_status["enabled"] and company_tracking_status["target_channels"]:
        check_company_recruitment_thread.start()

###################################################################################################################################
# Torn company ID to track
COMPANY_ID = "ID"

# Update time (18:30 GMT)
UPDATE_HOUR = 18
UPDATE_MINUTE = 30
TIMEZONE = pytz.timezone('GMT')

# Dictionary to track active embeds for updates
active_embeds = {}


# Modify the CompanyDataStore class to add aggregation methods
class CompanyDataStore:
    """Central store for company data across the application"""
    def __init__(self):
        self.companies: Dict[str, CompanyData] = {}
        
    def get_company(self, company_id: str) -> Optional['CompanyData']:
        """Get company data for a specific company ID, or None if not found"""
        return self.companies.get(company_id)
        
    def add_or_update_company(self, company_data: 'CompanyData') -> None:
        """Add or update company data in the store"""
        self.companies[company_data.company_id] = company_data
        
    def remove_company(self, company_id: str) -> None:
        """Remove company data from the store"""
        if company_id in self.companies:
            del self.companies[company_id]
            
    def get_all_company_ids(self) -> list:
        """Get a list of all company IDs in the store"""
        return list(self.companies.keys())
    
    def get_all_companies(self) -> Dict[str, 'CompanyData']:
        """Get a dictionary of all companies in the store"""
        return self.companies
    
    def get_combined_profits(self) -> dict:
        """Get combined profits from all companies"""
        combined = {
            'daily': {'gross': 0, 'net': 0, 'total_wages': 0, 'advertising_budget': 0},
            'monthly': {'gross': 0, 'net': 0, 'total_wages': 0, 'advertising_budget': 0},
            'annual': {'gross': 0, 'net': 0, 'total_wages': 0, 'advertising_budget': 0}
        }
        
        for company in self.companies.values():
            try:
                profits = company.calculate_profits()
                for period in ['daily', 'monthly', 'annual']:
                    for metric in ['gross', 'net', 'total_wages', 'advertising_budget']:
                        combined[period][metric] += profits[period][metric]
            except Exception as e:
                print(f"Error calculating profits for company {company.company_id}: {e}")
                
        return combined
    
    def get_combined_ad_budget(self) -> int:
        """Get combined advertising budget from all companies"""
        return sum(company.get_advertising_budget() for company in self.companies.values())
    
    def get_combined_wages(self) -> int:
        """Get combined wages from all companies"""
        return sum(company.calculate_total_wages() for company in self.companies.values())
    
    def generate_excel_report(self) -> bytes:
        """Generate an Excel report with data from all companies"""
        # Create a BytesIO object to store the Excel file
        output = io.BytesIO()
        
        # Create a Pandas Excel writer
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            # First create a summary sheet
            summary_data = {
                'Company ID': [],
                'Company Name': [],
                'Daily Gross': [],
                'Daily Net': [],
                'Monthly Net': [],
                'Annual Net': [],
                'Total Wages': [],
                'Ad Budget': []
            }
            
            # Add data for each company
            for company_id, company in self.companies.items():
                profits = company.calculate_profits()
                
                summary_data['Company ID'].append(company_id)
                summary_data['Company Name'].append(company.get_company_name())
                summary_data['Daily Gross'].append(profits['daily']['gross'])
                summary_data['Daily Net'].append(profits['daily']['net'])
                summary_data['Monthly Net'].append(profits['monthly']['net'])
                summary_data['Annual Net'].append(profits['annual']['net'])
                summary_data['Total Wages'].append(profits['daily']['total_wages'])
                summary_data['Ad Budget'].append(company.get_advertising_budget())
            
            # Create the summary dataframe
            df_summary = pd.DataFrame(summary_data)
            
            # Write summary sheet
            df_summary.to_excel(writer, sheet_name='Summary', index=False)
            
            # Create a sheet for each company
            for company_id, company in self.companies.items():
                # Create company-specific dataframe
                company_data = {
                    'Metric': ['Company Name', 'Employees', 'Environment', 'Popularity', 
                              'Daily Gross', 'Daily Net', 'Monthly Net', 'Annual Net',
                              'Total Wages', 'Ad Budget'],
                    'Value': [
                        company.get_company_name(),
                        company.get_employee_count(),
                        company.get_company_environment(),
                        company.get_company_popularity(),
                        f"${company.calculate_profits()['daily']['gross']:,.0f}",
                        f"${company.calculate_profits()['daily']['net']:,.0f}",
                        f"${company.calculate_profits()['monthly']['net']:,.0f}",
                        f"${company.calculate_profits()['annual']['net']:,.0f}",
                        f"${company.calculate_total_wages():,.0f}",
                        f"${company.get_advertising_budget():,.0f}"
                    ]
                }
                
                # Convert to dataframe
                df_company = pd.DataFrame(company_data)
                
                # Create employee dataframe
                employees = []
                for emp_id, emp_data in company.employees.items():
                    employees.append({
                        'ID': emp_id,
                        'Name': emp_data['name'],
                        'Position': emp_data['position'],
                        'Effectiveness': emp_data['effectiveness']['total'],
                        'Wage': emp_data['wage']
                    })
                
                # Convert to dataframe
                df_employees = pd.DataFrame(employees) if employees else pd.DataFrame()
                
                # Get stock data
                stock_data = []
                for item, data in company.stock_data.items():
                    stock_data.append({
                        'Item': item,
                        'In Stock': data.get('in_stock', 0),
                        'Price': data.get('price', 0),
                        'Total Value': data.get('in_stock', 0) * data.get('price', 0)
                    })
                
                # Convert to dataframe
                df_stock = pd.DataFrame(stock_data) if stock_data else pd.DataFrame()
                
                # Get tab name (use company name, but limit to 31 chars for Excel)
                sheet_name = company.get_company_name()
                if len(sheet_name) > 31:
                    sheet_name = sheet_name[:28] + "..."
                
                # Write company overview
                df_company.to_excel(writer, sheet_name=sheet_name, index=False)
                
                # Write employees if we have any
                if not df_employees.empty:
                    df_employees.to_excel(writer, sheet_name=sheet_name, startrow=len(df_company) + 2, index=False)
                
                # Write stock data if we have any
                if not df_stock.empty:
                    df_stock.to_excel(writer, sheet_name=sheet_name, 
                                    startrow=len(df_company) + len(df_employees) + 4, index=False)
                
                # Format the spreadsheet with the workbook object
                workbook = writer.book
                worksheet = writer.sheets[sheet_name]
                
                # Add some formats
                header_format = workbook.add_format({
                    'bold': True, 
                    'text_wrap': True, 
                    'valign': 'top', 
                    'bg_color': '#D3D3D3',
                    'border': 1
                })
                
                # Apply the header format
                for col_num, value in enumerate(df_company.columns.values):
                    worksheet.write(0, col_num, value, header_format)
        
        # Get the bytes value of the output
        output.seek(0)
        return output.getvalue()


# Create a button class for downloading the Excel report
class DownloadExcelButton(ui.Button):
    def __init__(self):
        super().__init__(
            style=discord.ButtonStyle.secondary,
            label="⬇️ Download XLSX",
            custom_id="download_xlsx"
        )
    
    async def callback(self, interaction: discord.Interaction):
        """Generate and send the Excel file when the button is clicked"""
        await interaction.response.defer(ephemeral=True)
        
        try:
            # Generate the Excel report
            excel_data = company_store.generate_excel_report()
            
            # Create a file object from the bytes
            file = discord.File(
                fp=io.BytesIO(excel_data),
                filename="company_report.xlsx"
            )
            
            # Send the file to the user
            await interaction.followup.send(
                content="Here's your company report:",
                file=file,
                ephemeral=True
            )
        except Exception as e:
            print(f"Error generating Excel report: {e}")
            await interaction.followup.send(
                content=f"Error generating report: {e}",
                ephemeral=True
            )


# Create the Upper Management panel view
class UpperManagementView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)  # Buttons don't time out
        self.message = None
        
        # Add the download button
        self.add_item(DownloadExcelButton())
    
    async def start(self, interaction):
        """Start the view and send the initial embed"""
        try:
            # Check if we have any companies
            if not company_store.get_all_company_ids():
                await interaction.followup.send(
                    "No companies found. Please add at least one director panel first.",
                    ephemeral=True
                )
                return None
            
            # Create the embed
            embed = self.get_upper_management_embed()
            
            # Send the response with the embed and view
            await interaction.followup.send(embed=embed, view=self)
            
            # Get the message from the interaction response
            self.message = await interaction.original_response()
            
            return self.message
        
        except Exception as e:
            print(f"Error in UpperManagementView start method: {e}")
            await interaction.followup.send(f"An error occurred: {e}", ephemeral=True)
            return None
    
    def get_upper_management_embed(self):
        """Create the upper management overview embed"""
        try:
            # Get combined data
            combined_profits = company_store.get_combined_profits()
            combined_ad_budget = company_store.get_combined_ad_budget()
            combined_wages = company_store.get_combined_wages()
            company_count = len(company_store.get_all_company_ids())
            
            # Create embed
            embed = discord.Embed(
                title="Upper Management Panel",
                description="Management Overview",
                color=0xA2C4E0  # Light blue color
            )
            
            # Move budget information to value field (not automatically bolded)
            embed.add_field(
                name="**Total Ad Budget**:", 
                value=f"${combined_ad_budget:,}",
                inline=False
            )
            
            embed.add_field(
                name="**Total Wage Budget**:", 
                value=f"${combined_wages:,}",
                inline=False
            )
            
            # Format the profit table
            def format_currency(amount):
                return f"${amount:,.0f}"
            
            # Create the profit table
            table = "```\n"
            table += f"{'':10} {'Total Gross Profit':20} {'Total Net Profit':20}\n"
            table += f"{'Daily':10} {format_currency(combined_profits['daily']['gross']):20} {format_currency(combined_profits['daily']['net']):20}\n"
            table += f"{'Monthly':10} {format_currency(combined_profits['monthly']['gross']):20} {format_currency(combined_profits['monthly']['net']):20}\n"
            table += f"{'Annual':10} {format_currency(combined_profits['annual']['gross']):20} {format_currency(combined_profits['annual']['net']):20}\n"
            table += "```"
            
            embed.add_field(
                name="\u200b",
                value=table,
                inline=False
            )
            
            # Add footer with company count and last updated timestamp
            now = datetime.now(TIMEZONE)
            embed.set_footer(text=f"Managing {company_count} companies • Last Updated: {now.strftime('%Y-%m-%d %H:%M:%S')}")
            
            return embed
            
        except Exception as e:
            print(f"Error in get_upper_management_embed: {e}")
            return discord.Embed(
                title="Error",
                description=f"An unexpected error occurred: {e}",
                color=discord.Color.red()
            )

# Add the upper management command
@client.tree.command(name="upper_management", description="Show the upper management panel with combined company data")
async def upper_management(interaction: discord.Interaction):
   
    try:
        # Defer the response
        await interaction.response.defer(ephemeral=False)
        
        # Create and start the panel view
        view = UpperManagementView()
        await view.start(interaction)
    
    except Exception as e:
        print(f"Error in upper_management command: {e}")
        await interaction.followup.send(f"An unexpected error occurred: {e}", ephemeral=True)


# Initialize the global company data store
company_store = CompanyDataStore()

class CompanyData:
    """Class to handle fetching and storing company data"""
    def __init__(self, company_id, api_key):
        self.company_id = company_id
        self.api_key = api_key
        self.basic_data = {}
        self.detailed_data = {}
        self.employee_data = {}
        self.stock_data = {}
        self.last_updated = None
        self.company_name = None
        
        # New detailed data attributes
        self.company_funds = 0
        self.company_bank = 0
        self.popularity = 0
        self.efficiency = 0
        self.environment = 0
        self.trains_available = 0
        self.advertising_budget = 0
        self.company_value = 0
        
        # Enhanced employee data storage
        self.employees = {}  # Dictionary to store comprehensive employee information
    
    async def fetch_all_data(self):
        """Fetch all company data from the API"""
        basic_success = await self.fetch_basic_data()
        detailed_success = await self.fetch_detailed_data()
        employee_success = await self.fetch_employee_data()
        stock_success = await self.fetch_stock_data()
        
        self.last_updated = datetime.now(TIMEZONE)
        
        # Save/update this company in the global store
        company_store.add_or_update_company(self)
        
        # Return True if we got at least the basic data
        return basic_success
    
    async def fetch_basic_data(self):
        """Fetch basic company profile data"""
        try:
            url = f"https://api.torn.com/company/{self.company_id}?selections=profile&key={self.api_key}"
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Check for API error
                        if 'error' in data:
                            print(f"API Error: {data['error']}")
                            return False
                            
                        # Get company profile data
                        self.basic_data = data.get('company', {})
                        # Get company name
                        self.company_name = self.basic_data.get('name', f"Company {self.company_id}")
                        
                        # Debug print
                        print(f"Basic Data Fetched: {self.basic_data}")
                        
                        return True
                    else:
                        print(f"Failed to fetch basic data. Status code: {response.status}")
                        return False
                    
        except Exception as e:
            print(f"Error in fetch_basic_data: {e}")
            return False
            
    async def fetch_detailed_data(self):
        """Fetch detailed company data"""
        try:
            url = f"https://api.torn.com/company/{self.company_id}?selections=detailed&key={self.api_key}"
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Check for API error
                        if 'error' in data:
                            print(f"API Error: {data['error']}")
                            return False
                            
                        # Get detailed company data
                        detailed_data = data.get('company_detailed', {})
                        self.detailed_data = detailed_data
                        
                        # Extract and store specific values
                        self.company_funds = detailed_data.get('company_funds', 0)
                        self.company_bank = detailed_data.get('company_bank', 0)
                        self.popularity = detailed_data.get('popularity', 0)
                        self.efficiency = detailed_data.get('efficiency', 0)
                        self.environment = detailed_data.get('environment', 0)
                        self.trains_available = detailed_data.get('trains_available', 0)
                        self.advertising_budget = detailed_data.get('advertising_budget', 0)
                        self.company_value = detailed_data.get('value', 0)
                        
                        return True
                    return False
        except Exception as e:
            print(f"Error in fetch_detailed_data: {e}")
            return False
    
    async def fetch_employee_data(self):
        """Fetch company employees data with comprehensive details"""
        try:
            url = f"https://api.torn.com/company/{self.company_id}?selections=employees&key={self.api_key}"
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Check for API error
                        if 'error' in data:
                            print(f"API Error: {data['error']}")
                            return False
                            
                        raw_employee_data = data.get('company_employees', {})
                        
                        # Process and store detailed employee information
                        self.employees = {}
                        for emp_id, emp_info in raw_employee_data.items():
                            self.employees[emp_id] = {
                                'id': emp_id,
                                'name': emp_info.get('name', 'Unknown'),
                                'position': emp_info.get('position', 'Unknown'),
                                'days_in_company': emp_info.get('days_in_company', 0),
                                'wage': emp_info.get('wage', 0),
                                
                                # Skills
                                'skills': {
                                    'manual_labor': emp_info.get('manual_labor', 0),
                                    'intelligence': emp_info.get('intelligence', 0),
                                    'endurance': emp_info.get('endurance', 0)
                                },
                                
                                # Effectiveness breakdown
                                'effectiveness': {
                                    'total': emp_info.get('effectiveness', {}).get('total', 0),
                                    'breakdown': emp_info.get('effectiveness', {})
                                },
                                
                                # Last action details
                                'last_action': {
                                    'status': emp_info.get('last_action', {}).get('status', 'Unknown'),
                                    'timestamp': emp_info.get('last_action', {}).get('timestamp', 0),
                                    'relative': emp_info.get('last_action', {}).get('relative', 'Unknown')
                                },
                                
                                # Status details
                                'status': {
                                    'description': emp_info.get('status', {}).get('description', 'Unknown'),
                                    'state': emp_info.get('status', {}).get('state', 'Unknown'),
                                    'color': emp_info.get('status', {}).get('color', 'Unknown'),
                                    'details': emp_info.get('status', {}).get('details', '')
                                }
                            }
                        
                        # Also keep the original employee_data for backward compatibility
                        self.employee_data = raw_employee_data
                        return True
                    return False
        except Exception as e:
            print(f"Error in fetch_employee_data: {e}")
            return False
    
    async def fetch_stock_data(self):
        """Fetch company stock data"""
        try:
            url = f"https://api.torn.com/company/{self.company_id}?selections=stock&key={self.api_key}"
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Check for API error
                        if 'error' in data:
                            print(f"API Error: {data['error']}")
                            return False
                            
                        # Debug print
                        print("Stock Data Raw Response:")
                        print(json.dumps(data, indent=2))
                        
                        self.stock_data = data.get('company_stock', {})
                        
                        # Additional debug print
                        print("Processed Stock Data:")
                        print(json.dumps(self.stock_data, indent=2))
                        
                        return True
                    else:
                        print(f"Failed to fetch stock data. Status code: {response.status}")
                        return False
        except Exception as e:
            print(f"Error in fetch_stock_data: {e}")
            return False
    
    def get_company_name(self):
        """Get company name with HTML entities decoded"""
        name = self.company_name or f"Company {self.company_id}"
        decoded_name = html.unescape(name)
        print(f"Original name: {name}, Decoded name: {decoded_name}")  # Debug print
        return decoded_name
    
    def get_employee_count(self):
        """Get employee count and max employee count"""
        current = self.basic_data.get('employees_hired', 0)
        max_count = self.basic_data.get('employees_capacity', 0)
        return f"{current}/{max_count}"
    
    def get_stock_value(self):
        """Calculate total stock value and provide detailed stock information"""
        total_stock_value = 0
        stock_details = []
        
        for item, data in self.stock_data.items():
            # Calculate stock value
            stock_value = data.get('in_stock', 0) * data.get('price', 0)
            total_stock_value += stock_value
            
            # Create stock detail entry
            stock_details.append({
                'name': item,
                'in_stock': data.get('in_stock', 0),
                'price_per_unit': data.get('price', 0),
                'total_value': stock_value,
                'cost': data.get('cost', 0),
                'rrp': data.get('rrp', 0),
                'sold_amount': data.get('sold_amount', 0),
                'sold_worth': data.get('sold_worth', 0)
            })
        
        # Store detailed stock information
        self.detailed_stock_info = stock_details
        
        return total_stock_value

    def get_stock_details(self):
        """Return detailed stock information"""
        return getattr(self, 'detailed_stock_info', [])
    
    def get_company_environment(self):
        """Get company environment percentage"""
        return f"{self.environment}%"
    
    def get_company_popularity(self):
        """Get company popularity percentage"""
        return f"{self.popularity}%"
    
    def get_company_funds(self):
        """Get company funds"""
        return self.company_funds
    
    def get_advertising_budget(self):
        """Get company advertising budget"""
        return self.advertising_budget

    def calculate_total_wages(self):
        """Calculate total wages for all employees"""
        total_wages = sum(employee['wage'] for employee in self.employees.values())
        return total_wages

    def calculate_profits(self):
        """Calculate profits based on API data"""
        # Daily income is directly available in the API
        daily_income = self.basic_data.get('daily_income', 0)
        
        # Calculate total employee wages
        daily_total_wages = self.calculate_total_wages()
        
        # Get advertising budget
        daily_advertising_budget = self.advertising_budget
        
        # Debug print to verify calculations
        print("Profit Calculation Breakdown:")
        print(f"Daily Income: ${daily_income:,}")
        print(f"Total Daily Wages: ${daily_total_wages:,}")
        print(f"Daily Advertising Budget: ${daily_advertising_budget:,}")
        
        # Calculate net profit
        daily_net = daily_income - daily_total_wages - daily_advertising_budget
        
        print(f"Daily Net Profit: ${daily_net:,}")
        
        return {
            'daily': {
                'gross': daily_income,
                'net': daily_net,
                'total_wages': daily_total_wages,
                'advertising_budget': daily_advertising_budget
            },
            'monthly': {
                'gross': daily_income * 30,
                'net': daily_net * 30,
                'total_wages': daily_total_wages * 30,
                'advertising_budget': daily_advertising_budget * 30
            },
            'annual': {
                'gross': daily_income * 365,
                'net': daily_net * 365,
                'total_wages': daily_total_wages * 365,
                'advertising_budget': daily_advertising_budget * 365
            }
        }
    
    def get_upgrade_details(self):
        """Get upgrade details"""
        upgrades = self.detailed_data.get('upgrades', {})
        return {
            'company_size': upgrades.get('company_size', 0),
            'staffroom_size': upgrades.get('staffroom_size', 'Level 1'),
            'storage_size': upgrades.get('storage_size', 'Level 1'),
            'storage_space': upgrades.get('storage_space', 0)
        }
    
    def get_employee_sorted_by_effectiveness(self, limit=10):
        """Get employees sorted by effectiveness"""
        # Use the new self.employees dictionary
        employees = []
        
        for emp_id, emp_data in self.employees.items():
            employees.append({
                'name': emp_data['name'],
                'position': emp_data['position'],
                'effectiveness': emp_data['effectiveness']['total']
            })
        
        # Sort by effectiveness (highest first)
        sorted_employees = sorted(employees, key=lambda x: x['effectiveness'], reverse=True)
        
        # Get the highest effectiveness value for the title
        highest_effectiveness = sorted_employees[0]['effectiveness'] if sorted_employees else 0
        
        return sorted_employees[:limit], highest_effectiveness


class DirectorPanelView(discord.ui.View):
    """View for the director panel with navigation buttons"""
    def __init__(self, company_id, api_key):
        super().__init__(timeout=None)  # Buttons don't time out
        self.current_page = 0  # 0: Financial, 1: Employee, 2: Upgrade
        self.message = None
        self.company_id = company_id
        self.api_key = api_key
        
        # Get from data store or create new
        self.company_data = company_store.get_company(company_id)
        if not self.company_data:
            self.company_data = CompanyData(company_id, api_key)

    def _update_button_labels(self):
        """Update button labels based on current page"""
        if self.current_page == 0:  # Financial Overview
            self.previous_button.label = "◀️ Upgrades"
            self.next_button.label = "Employees ▶️"
        elif self.current_page == 1:  # Employee Overview
            self.previous_button.label = "◀️ Financial"
            self.next_button.label = "Upgrades ▶️"
        else:  # Upgrade Overview
            self.previous_button.label = "◀️ Employees"
            self.next_button.label = "Financial ▶️"

    async def update_message(self):
        """Update the message with fresh data and current page buttons"""
        if not self.message:
            return
        
        # Update button labels
        self._update_button_labels()
        
        # Get the current embed
        embed = self.get_current_embed()
        
        # Edit the message with new embed and updated buttons
        await self.message.edit(embed=embed, view=self)

    async def start(self, interaction):
        """Start the view and send the initial embed"""
        try:
            # Make sure data is loaded
            fetch_success = await self.company_data.fetch_all_data()
            
            if not fetch_success:
                await interaction.followup.send("Failed to fetch company data. Please check your API key and company ID.", ephemeral=True)
                return None
            
            # Save to data store
            company_store.add_or_update_company(self.company_data)
            
            # Update button labels
            self._update_button_labels()
            
            embed = self.get_current_embed()
            
            # Send the response with the embed and view
            await interaction.followup.send(embed=embed, view=self)
            
            # Get the message from the interaction response
            self.message = await interaction.original_response()
            
            # Store message ID and channel ID for updates
            active_embeds[self.message.id] = {
                'channel_id': interaction.channel_id,
                'message_id': self.message.id,
                'company_id': self.company_id,
                'api_key': self.api_key,
                'view': self
            }
            
            return self.message
        except Exception as e:
            print(f"Error in start method: {e}")
            await interaction.followup.send(f"An error occurred: {e}", ephemeral=True)
            return None

    def get_current_embed(self):
        """Get the current embed based on page index"""
        if self.current_page == 0:
            return self.get_financial_embed()
        elif self.current_page == 1:
            return self.get_employee_embed()
        else:
            return self.get_upgrade_embed()

    def get_financial_embed(self):
        """Create financial overview embed with a properly formatted and aligned income table."""
        try:
            # Ensure company data is loaded
            if not self.company_data.basic_data:
                return discord.Embed(
                    title="Error",
                    description="Unable to fetch company data",
                    color=discord.Color.red()
                )

            # Get company name
            company_name = html.unescape(self.company_data.get_company_name())
            # Debug profit calculation
            profits = self.company_data.calculate_profits()
            print("Calculated Profits:", json.dumps(profits, indent=2))

            # Safely calculate total wages
            try:
                total_wages = self.company_data.calculate_total_wages()
            except Exception as wage_error:
                print(f"Error calculating wages: {wage_error}")
                total_wages = 0

            # Get financial data
            daily_income = self.company_data.basic_data.get('daily_income', 0)
            advertising_budget = self.company_data.get_advertising_budget()  # Get advertising budget
            daily_net = daily_income - total_wages - advertising_budget

            # Create embed
            embed = discord.Embed(
                title=f"Director Panel • {company_name}",
                color=0xC1D1E6  # Light blue color
            )

            # Add company stats
            try:
                # Prepare stock information
                stock_display = "0"
                for item, data in self.company_data.stock_data.items():
                    stock_display = str(data.get('in_stock', 0))
                    break

                embed.add_field(name="Employees", value=self.company_data.get_employee_count(), inline=True)
                embed.add_field(name="Stock", value=stock_display, inline=True)
                embed.add_field(name="Environment", value=self.company_data.get_company_environment(), inline=True)
                embed.add_field(name="Popularity", value=self.company_data.get_company_popularity(), inline=True)
                embed.add_field(name="Ad Budget", value=f"${advertising_budget:,}", inline=True)
                embed.add_field(name="Wage Budget", value=f"${total_wages:,}", inline=True)  # NEW FIELD
            except Exception as stats_error:
                print(f"Error adding company stats: {stats_error}")

            # Profit Calculations
            def format_currency(amount):
                """Format large numbers with comma separators and no decimal"""
                return f"${amount:,.0f}"

            # Define column widths dynamically
            col1_width = 9  # "Daily", "Monthly", "Annual" fit within 9 spaces
            col2_width = max(len(format_currency(daily_income * 365)), len("Gross Profit")) + 2
            col3_width = max(len(format_currency(daily_net * 365)), len("Net Profit")) + 2

            # Construct a properly formatted table
            financial_table = (
                "```"  # Start of code block for formatting
                f"{'':<{col1_width}} | {'Gross Profit':<{col2_width}} | {'Net Profit':<{col3_width}}\n"
                f"{'-' * col1_width} | {'-' * col2_width} | {'-' * col3_width}\n"
                f"{'Daily':<{col1_width}} | {format_currency(daily_income):<{col2_width}} | {format_currency(daily_net):<{col3_width}}\n"
                f"{'Monthly':<{col1_width}} | {format_currency(daily_income * 30):<{col2_width}} | {format_currency(daily_net * 30):<{col3_width}}\n"
                f"{'Annual':<{col1_width}} | {format_currency(daily_income * 365):<{col2_width}} | {format_currency(daily_net * 365):<{col3_width}}\n"
                "```"  # End of code block
            )

            # Add financial table to embed
            embed.add_field(name="📊 Financial Summary", value=financial_table, inline=False)

            # Add footer with last updated timestamp
            last_updated = self.company_data.last_updated.strftime('%Y-%m-%d %H:%M:%S') if self.company_data.last_updated else "Unknown"
            embed.set_footer(text=f"📅 Last Updated: {last_updated} • Company ID: {self.company_id}")

            return embed

        except Exception as e:
            print(f"Unexpected error in get_financial_embed: {e}")
            return discord.Embed(
                title="Error",
                description=f"An unexpected error occurred: {e}",
                color=discord.Color.red()
            )

    def get_employee_embed(self):
        """Create a well-formatted employee overview embed that scales well inside Discord embeds."""
        company_name = html.unescape(self.company_data.get_company_name())  # Fix encoding

        # Dynamically get all employees
        sorted_employees, highest_effectiveness = self.company_data.get_employee_sorted_by_effectiveness(limit=len(self.company_data.employees))

        embed = discord.Embed(
            title=f"Director Panel • {company_name}",
            description="📋 **Employee List**",
            color=0xC1D1E6  # Light blue color
        )

        if sorted_employees:  # Only add if employees exist
            table_header = "Name             | Position             | Effectiveness\n"
            table_header += "-------------------------------------------------------\n"

            # Split employees into smaller groups to fit within the 1024-character limit
            chunk_size = 12  # Adjust if needed
            for i in range(0, len(sorted_employees), chunk_size):
                chunk = sorted_employees[i:i + chunk_size]
                table_rows = [
                    f"{emp['name']:<16} | {emp['position']:<20} | {emp['effectiveness']:<5}"
                    for emp in chunk
                ]
                table_content = table_header + "\n".join(table_rows)

                embed.add_field(name="\u200b", value=f"```{table_content}```", inline=False)

        # Add footer with last updated timestamp
        last_updated = self.company_data.last_updated.strftime('%Y-%m-%d %H:%M:%S') if self.company_data.last_updated else "Unknown"
        embed.set_footer(text=f"📅 Last Updated: {last_updated} • Company ID: {self.company_id}")

        return embed

    def get_upgrade_embed(self):
        """Create upgrade overview embed with a properly formatted table."""
        company_name = html.unescape(self.company_data.get_company_name())  # Fix encoding
        upgrades = self.company_data.get_upgrade_details()
        company_value = self.company_data.detailed_data.get('value', 0)

        # Create embed
        embed = discord.Embed(
            title = f"Director Panel • {company_name}",
            color=0xC1D1E6  # Light blue color
        )

        # Table Header
        upgrade_table = (
            "```"  # Code block start
            "Upgrade Type      | Value\n"
            "------------------|------\n"
            f"Company Size      | {upgrades['company_size']} Man\n"
            f"Staffroom Size    | {upgrades['staffroom_size']}\n"
            f"Storage Size      | {upgrades['storage_size']}\n"
            f"Company Value     | ${company_value:,}\n"
            "```"  # Code block end
        )

        # Add table to embed
        embed.add_field(name="Company Upgrades", value=upgrade_table, inline=False)

        # Add footer with last updated timestamp
        last_updated = self.company_data.last_updated.strftime('%Y-%m-%d %H:%M:%S') if self.company_data.last_updated else "Unknown"
        embed.set_footer(text=f"📅 Last Updated: {last_updated} • Company ID: {self.company_id}")

        return embed

    @discord.ui.button(label="◀️ Upgrades", style=discord.ButtonStyle.danger, custom_id="previous")
    async def previous_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Go to the previous page"""
        # Update page (wrap around if needed)
        self.current_page = (self.current_page - 1) % 3
        
        # Update button labels
        self._update_button_labels()
        
        # Update embed
        embed = self.get_current_embed()
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label="Employees ▶️", style=discord.ButtonStyle.success, custom_id="next")
    async def next_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Go to the next page"""
        # Update page (wrap around if needed)
        self.current_page = (self.current_page + 1) % 3
        
        # Update button labels
        self._update_button_labels()
        
        # Update embed
        embed = self.get_current_embed()
        await interaction.response.edit_message(embed=embed, view=self)


@client.tree.command(name="director_panel_add", description="Add a company director panel with custom company ID and API key")
async def director_panel_add(
    interaction: discord.Interaction, 
    company_torn_id: str,
    limited_api_key: str
):
    """Slash command to add a director panel with custom company ID and API key"""
    try:
        # Make the initial response ephemeral to hide the API key
        await interaction.response.defer(ephemeral=True)
        
        # Create company data object and fetch data
        test_data = CompanyData(company_torn_id, limited_api_key)
        fetch_success = await test_data.fetch_all_data()
        
        # Save to data store
        company_store.add_or_update_company(test_data)
        
        if not fetch_success or not test_data.basic_data:
            await interaction.followup.send(
                "Failed to add the director panel. Please check your company ID and API key.", 
                ephemeral=True
            )
            return
        
        # Create view
        view = DirectorPanelView(company_torn_id, limited_api_key)
        view.company_data = test_data  # Use the already fetched data
        view._update_button_labels()
        
        # If successful, send a public message with the panel
        channel = interaction.channel
        embed = view.get_current_embed()
        
        # Debug: print the company name to see if it's properly unescaped
        print(f"Company Name: {test_data.get_company_name()}")
        print(f"Basic Data: {test_data.basic_data}")
        
        message = await channel.send(embed=embed, view=view)
        view.message = message
        
        # Store message ID and channel ID for updates
        active_embeds[message.id] = {
            'channel_id': interaction.channel_id,
            'message_id': message.id,
            'company_id': company_torn_id,
            'api_key': limited_api_key,
            'view': view
        }
        
        # Send confirmation to the user (still ephemeral)
        await interaction.followup.send(
            f"Director panel for company ID {company_torn_id} has been added successfully!", 
            ephemeral=True
        )
        
    except Exception as e:
        print(f"Error in director_panel_add: {e}")
        await interaction.followup.send(f"An unexpected error occurred: {e}", ephemeral=True)


# Add a utility command to get company data from anywhere in your code
@client.tree.command(name="company_info", description="Get specific information about a company")
async def company_info(
    interaction: discord.Interaction,
    company_id: str,
    info_type: str = "summary"  # Options: summary, employees, finances, stock
):
    """Get information about a specific company"""
    await interaction.response.defer(ephemeral=True)
    
    # Check if we have data for this company
    company_data = company_store.get_company(company_id)
    
    if not company_data:
        await interaction.followup.send(f"No data found for company ID {company_id}. Please add a director panel for this company first.", ephemeral=True)
        return
    
    # Create different responses based on the info_type
    if info_type.lower() == "summary":
        company_name = html.unescape(company_data.get_company_name())
        employee_count = company_data.get_employee_count()
        popularity = company_data.get_company_popularity()
        environment = company_data.get_company_environment()
        
        response = f"**{company_name}** (ID: {company_id})\n"
        response += f"Employees: {employee_count}\n"
        response += f"Popularity: {popularity}\n"
        response += f"Environment: {environment}\n"
        
        await interaction.followup.send(response, ephemeral=True)
    
    elif info_type.lower() == "employees":
        sorted_employees, _ = company_data.get_employee_sorted_by_effectiveness()
        
        if not sorted_employees:
            await interaction.followup.send("No employee data available.", ephemeral=True)
            return
        
        response = f"**Top Employees** for {company_data.get_company_name()}:\n```"
        for i, emp in enumerate(sorted_employees[:5], 1):
            response += f"{i}. {emp['name']} - {emp['position']} - Effectiveness: {emp['effectiveness']}\n"
        response += "```"
        
        await interaction.followup.send(response, ephemeral=True)
    
    elif info_type.lower() == "finances":
        profits = company_data.calculate_profits()
        
        response = f"**Financial Summary** for {company_data.get_company_name()}:\n```"
        response += f"Daily Gross: ${profits['daily']['gross']:,.0f}\n"
        response += f"Daily Net: ${profits['daily']['net']:,.0f}\n"
        response += f"Monthly Net: ${profits['monthly']['net']:,.0f}\n"
        response += f"Annual Net: ${profits['annual']['net']:,.0f}\n"
        response += "```"
        
        await interaction.followup.send(response, ephemeral=True)
    
    elif info_type.lower() == "stock":
        if not company_data.stock_data:
            await interaction.followup.send("No stock data available.", ephemeral=True)
            return
        
        response = f"**Stock Information** for {company_data.get_company_name()}:\n```"
        for item, data in company_data.stock_data.items():
            response += f"{item}: {data.get('in_stock', 0)} units at ${data.get('price', 0):,.0f} each\n"
        response += "```"
        
        await interaction.followup.send(response, ephemeral=True)
    
    else:
        await interaction.followup.send(f"Unknown info type: {info_type}. Valid types are: summary, employees, finances, stock", ephemeral=True)


# Update the daily update task to use the company data store
@tasks.loop(minutes=1)
async def check_for_updates():
    """Check if it's time to update the embeds"""
    now = datetime.now(TIMEZONE)
    
    # Check if it's update time (18:30 GMT)
    if now.hour == UPDATE_HOUR and now.minute == UPDATE_MINUTE:
        await update_all_embeds()

# Update the update_all_embeds function to also update any active upper management panels
async def update_all_embeds():
    """Update all active embeds with fresh data"""
    # First update company data
    for company_id in company_store.get_all_company_ids():
        try:
            company = company_store.get_company(company_id)
            if company:
                await company.fetch_all_data()
        except Exception as e:
            print(f"Error updating company {company_id}: {e}")
    
    # Update each active embed
    for message_id, data in list(active_embeds.items()):
        try:
            channel_id = data['channel_id']
            company_id = data.get('company_id')
            
            channel = client.get_channel(channel_id)
            
            if not channel:
                continue
                
            # Get the message
            try:
                message = await channel.fetch_message(message_id)
                
                # Check if this is a company panel or upper management panel
                if company_id:
                    # Company panel
                    api_key = data['api_key']
                    company_data = company_store.get_company(company_id)
                    
                    if not company_data:
                        continue
                    
                    # Create fresh view
                    view = DirectorPanelView(company_id, api_key)
                    view.company_data = company_data
                    view.message = message
                    
                    # Set the current page based on the previous view
                    previous_view = data.get('view')
                    if previous_view:
                        view.current_page = previous_view.current_page
                    
                    # Update the message
                    embed = view.get_current_embed()
                    await message.edit(embed=embed, view=view)
                    
                    # Update the stored view
                    active_embeds[message_id]['view'] = view
                else:
                    # Upper management panel
                    view = UpperManagementView()
                    view.message = message
                    
                    # Update the message
                    embed = view.get_upper_management_embed()
                    await message.edit(embed=embed, view=view)
                    
            except discord.NotFound:
                # Message no longer exists, remove from active embeds
                del active_embeds[message_id]
                
        except Exception as e:
            print(f"Error updating embed {message_id}: {e}")

###################################################################################################################################






###################################################################################################################################

async def on_message(message):
    print(f"Message received: {message.content}")
    await client.process_commands(message)

#THIS TOKEN IS FOR TEST_ENV -> 
#USE THIS TO TEST UPDATES TO BOT CONCURRENTLY WITH THE PRODUCTION VERSION
client.run("token_goes_here")


