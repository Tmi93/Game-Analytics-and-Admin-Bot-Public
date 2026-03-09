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
from matplotlib.ticker import FormatStrFormatter
import matplotlib as mpl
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
import math


###################################### Bot Information and Search Codes #########################################

#   SC = Search Code


'''

    SC0 
Info: Global Variable List

    SC1 
Info: API Key Rotation Class, used to rotate API Keys in order to stay within required request limitations

    SC2
Info: Username Fetcher Class

    SC3
Info: Bot Initialization Class

    SC4
Name: /oc2_payouts
Info: Pulls successful result data from API for latest Organized Crimes
    
    SC5
Name: /cerank
Info: Creates a list of the crime experience ranking of each member in descending order, and sends to discord
    
    SC6
Name: /warpayouts
Info: Divides and calculates war payments from user arguments to each member on their war contribution

    SC7
Name: /playergraph
Info: Creates a line chart using arguments for player ID, chosen stat, and amount of days, and sends as png to discord 
    
     SC8
Name: /playerinfo
Info: Creates a summary of multiple stats using arguments for player ID, and amount of days, and sends to discord

    SC9
Name: /factiontable
Info: Creates a top or bottom stat ranking for faction members from a requested faction ID, and sends to discord
    
    SC10
Name: /compare_member_data
Info: Compares member data across multiple user provided faction IDs for multiple user stats

    SC11
Name: /factionspies
Info: Pulls battle stat spies of every faction member from a requestd faction ID, and sends as embed for each member to discord

    SC12
Name: /exportspies
Info: Pulls battle stat spies of every faction members from a requested faction ID, puts them into xlsx and sends file attachment to discord

    SC13
Name: /startarmoryalerts
Info: Starts armory alerts to ping a role when armory inventory for certain items is below a minimum threshold

    SC14
Name: /stoparmoryalerts
Info: Stops the armory alerts

    SC15
Name: /consumablesummary
Info: Provides a summary of the consumables in the Faction armory

    SC16
Name: /compare_fac_stats
Info: Compares faction spies of two factions

    SC17
Name: /create_admin_panel
Info: Creates an admin panel for ticket creation
'''

###################################### Obsolete Bot Commands #########################################
'''

    OBSOLETE-1
Name: /exclude
Info: Excludes ID(s) from PA Planning

    OBSOLETE-2
Name: /plan
Info: Plans teams from available faction members for PA teams, and sends to discord

    OBSOLETE-3
Name: /summary
Info: Creates a summary of success rate and income from the most recent PA results, and sends to discord

    OBSOLETE-4
Name: /ocpayouts 
Info: Divides the income from the PA results to the members, and sends URLs of each member to discord with the payout totals included

    OBSOLETE-5
Name: /addchain
Info: Adds chain ID(s) for the data source for the warpayments command

    OBSOLETE-6
Name: /warpayments
Info: Divides and calculates war payments from user arguments to each member on their war contribution
      using chain ID(s) as the data source, and sends URLs of each member to discord with the payout totals included

    OBSOLETE-7
Name: /addblacklist
Info: Adds player ID to be blacklisted from PA

    OBSOLETE-8
Name: /removeblacklist
Info: Remove player ID from the PA blacklist

    OBSOLETE-9
Name: /viewblacklist
Info: See who is on the PA blacklist

    OBSOLETE-10
Name: /start_gym_energy_updates
Info: Starts updating the database with gym energy

    OBSOLETE-11
Name: /stop_gym_energy_updates
Info: Stops updating the database with gym energy

    OBSOLETE-12
Info: Database gathering function

    OBSOLETE-13
Name: /stalknewsletters
Info: Tracks faction newsletters sent based on user id(s), and pings when a user sends a newsletter

    OBSOLETE-14
Name: /stopstalking
Info: Stops newsletter stalking

    OBSOLETE-15
Name: /warpanel
Info: Creates a war panel for user id(s) which updates every 5 minutes to track estimated energy remaining, booster cooldown, medical cooldown and rev %

'''

####################################################################################################################

logging.basicConfig(level=logging.INFO)

# setup discord
intents = discord.Intents.default()
intents.members = True
intents.message_content = True  # Ensure message content is received

################################################ Setup Help Command ################################################

class CustomHelpCommand(commands.DefaultHelpCommand):
    async def send_command_help(self, command):
        # Check if the command has a docstring
        if command.help:
            # If the command has a docstring, send it as the help message
            await self.get_destination().send(command.help)
        else:
            # If the command does not have a docstring, use the default help message
            await super().send_command_help(command)

############################ [SC0] - Global Variables ##############################
            
client = commands.Bot(command_prefix='~', intents=intents, help_command=CustomHelpCommand())


#Global variable to store chain IDs
chain_ids = []

#Get the current date
current_date = date.today()

#Global variable to store ce_rank_list
ce_rank_list = []

#Global variable to store excluded IDs
excluded_ids = []

#Global variable to store blacklisted ids
blacklisted_ids = []

#Global variable for the blacklist file
blacklist_file = "blacklist.txt"

#Global stakeout ids for stalking newsletters
stakeout_ids = []

#global newsletter counts for stalking newsletters
last_newsletter_counts = {}

#Global stakeout ids for the war panel
warpanel_ids = []

#global variable for the initial values for the war panel
initial_values = {}

# Initialize last_pull_time
last_pull_time = time.time()

# last state for item used changes to calculate cooldowns
last_state = {}

ping_faction = ()

error_code = None

# Global cache to store faction data
FACTION_DATA_CACHE = {}
################################################ Config ################################################

#save guild ids the bot will be used in
management_guild_id = ""
family_guild_id = ""
test_server_guild_id = ""


allowed_guilds = {"", "", ""} #save the allowed guilds to lock certain commands to admin or test servers
allowed_channel_ids = {"", ""} #set the allowed channel ids to lock use to certain channels

war_channel = ""
war_channel = ""
war_channel = ""
#test_channel = "" 
test_channel = "" 


BOT2_USER_ID = ""  #set user id for admin of BOT 1
BOT1_USER_ID = "" #set user id for admin of BOT 2


test_ping_role = "" #set test role id 
test_ping_role = "" #set test role id
test_ping_role = "" #set test role id


ping_role_id = ""
ping_role_id = ""
ping_role_id = ""


test_roles = {test_ping_role, test_ping_role, test_ping_role} #save the role ids as test roles
family_admin_roles = {} #create empty dict for admin roles in the family server


icon1 = "icon_url"
icon2 = "icon_url"
icon3 = "icon_url"
icon4 = "icon_url"


################################################ [SC1] API Key Rotation Classes ################################################

load_dotenv()

# Load API keys from environment
api_keys = os.getenv("api_keys", "").split(",")
fac1_api_keys = os.getenv("fac1_api_keys", "").split(",")
fac2_api_keys = os.getenv("fac2_api_keys", "").split(",")
fac3_api_keys = os.getenv("fac3_api_keys", "").split(",")

# Filter out empty strings that might come from trailing commas
api_keys = [k for k in api_keys if k.strip()]
fac1_api_keyss = [k for k in fac1_api_keys if k.strip()]
fac2_api_keys = [k for k in fac2_api_keys if k.strip()]
fac3_api_keyss = [k for k in fac3_api_keys if k.strip()]

class ApiKeyRotator:
    def __init__(self, keys):
        self.valid_keys = list(keys)
        random.shuffle(self.valid_keys)  # Shuffle to avoid always starting with the same key
        self.keys = collections.deque(self.valid_keys)
        self.lock = asyncio.Lock()
        self._initialized = False
        self.temporarily_blocked_keys = {}  # Track keys with temporary issues
        self.permanently_invalid_keys = set()  # Track permanently invalid keys
        
    async def validate_key(self, key):
        """Validates an API key by making a test request to the Torn API with retry logic."""
        if key in self.permanently_invalid_keys:
            return False
            
        current_time = time.time()
        if key in self.temporarily_blocked_keys:
            blocked_until = self.temporarily_blocked_keys[key]
            if current_time < blocked_until:
                # Key is still in cooldown
                wait_time = int(blocked_until - current_time)
                print(f"Key {key[:5]}... is cooling down for {wait_time} more seconds")
                return False
            else:
                # Cooldown expired, remove from blocked list
                del self.temporarily_blocked_keys[key]
        
        test_url = f"https://api.torn.com/user/?selections=&key={key}"
        
        # Retry logic for network issues
        for attempt in range(3):  # Try up to 3 times
            try:
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                    async with session.get(test_url) as response:
                        if response.status == 504:
                            # Gateway timeout - temporary issue, try again after a delay
                            if attempt < 2:  # Don't wait after the last attempt
                                wait_time = (attempt + 1) * 2  # Progressive backoff
                                print(f"Key validation retry in {wait_time}s: {key[:5]}... - Status 504")
                                await asyncio.sleep(wait_time)
                                continue
                            else:
                                # After 3 failures, cool down this key for 5 minutes
                                self.temporarily_blocked_keys[key] = current_time + 300
                                print(f"Key cooling down for 5min: {key[:5]}... - Persistent 504 errors")
                                return False
                                
                        if response.status != 200:
                            # Other HTTP errors
                            print(f"Key validation failed: {key[:5]}... - Status {response.status}")
                            # Cool down for 2 minutes
                            self.temporarily_blocked_keys[key] = current_time + 120
                            return False
                            
                        result = await response.json()
                        if "error" in result:
                            error_code = result["error"].get("code")
                            
                            # Handle different error codes
                            if error_code == 5:  # Too many requests
                                cooldown_time = 60  # 1 minute cooldown
                                self.temporarily_blocked_keys[key] = current_time + cooldown_time
                                print(f"Key rate limited: {key[:5]}... - Cooling down for {cooldown_time}s")
                                return False
                            elif error_code == 2:  # Invalid key
                                print(f"Key permanently invalid: {key[:5]}... - Error code {error_code}")
                                self.permanently_invalid_keys.add(key)
                                return False
                            elif error_code == 7:  # Incorrect access level
                                print(f"Key incorrect access level: {key[:5]}... - Error code {error_code}")
                                self.permanently_invalid_keys.add(key)
                                return False
                            else:
                                # Other API errors - temporary cooldown
                                print(f"Key validation failed: {key[:5]}... - Error code {error_code}")
                                self.temporarily_blocked_keys[key] = current_time + 120
                                return False
                                
                        # Success!
                        return True
                        
            except asyncio.TimeoutError:
                # Connection timeout
                if attempt < 2:
                    wait_time = (attempt + 1) * 2
                    print(f"Connection timeout, retrying in {wait_time}s: {key[:5]}...")
                    await asyncio.sleep(wait_time)
                else:
                    # After 3 timeout failures, cool down this key
                    self.temporarily_blocked_keys[key] = current_time + 180  # 3 minute cooldown
                    print(f"Key cooling down for 3min: {key[:5]}... - Connection timeouts")
                    return False
            except Exception as e:
                print(f"Key validation error: {key[:5]}... - {str(e)}")
                # Generic error - 2 minute cooldown
                self.temporarily_blocked_keys[key] = current_time + 120
                return False
                
        # If we get here, all retries failed
        return False

    async def initialize(self):
        """Validates and filters API keys with concurrent validation."""
        if self._initialized:
            return
            
        async with self.lock:
            # Use asyncio.gather for concurrent key validation
            validation_tasks = [self.validate_key(key) for key in list(self.keys)]
            
            # Validate all keys concurrently with a timeout
            try:
                validation_results = await asyncio.wait_for(
                    asyncio.gather(*validation_tasks, return_exceptions=True), 
                    timeout=30  # Overall timeout for initialization
                )
            except asyncio.TimeoutError:
                print("Key initialization timed out")
                validation_results = []
            
            # Filter valid keys
            valid_keys = [
                key for key, result in zip(list(self.keys), validation_results) 
                if result is True
            ]
            
            # Update key lists
            self.valid_keys = valid_keys
            random.shuffle(self.valid_keys)  # Shuffle to distribute load
            self.keys = collections.deque(self.valid_keys)

            print(f"Initialization complete. Valid keys: {len(self.valid_keys)}")
            
            if not self.valid_keys:
                raise Exception("No valid API keys available")

            self._initialized = True

    async def get_key(self):
        """Retrieves the next API key in rotation with retry logic."""
        if not self._initialized:
            await self.initialize()
        
        async with self.lock:
            # Check if we have any valid keys
            if not self.valid_keys:
                # Try to recover some keys from the temporarily blocked list
                current_time = time.time()
                recovered_keys = [k for k, blocked_until in self.temporarily_blocked_keys.items() 
                                 if current_time >= blocked_until and k not in self.permanently_invalid_keys]
                
                if recovered_keys:
                    print(f"Attempting to recover {len(recovered_keys)} keys from cooldown")
                    for key in recovered_keys:
                        if await self.validate_key(key):
                            self.valid_keys.append(key)
                            self.keys.append(key)
                            del self.temporarily_blocked_keys[key]
                
                if not self.valid_keys:
                    raise Exception("No valid API keys available and none can be recovered")
            
            # Try up to N keys before giving up
            for _ in range(min(len(self.valid_keys), 5)):
                key = self.keys[0]
                self.keys.rotate(-1)  # Move key to the end
                
                if key in self.permanently_invalid_keys:
                    # Remove from rotation if it's invalid
                    self.valid_keys.remove(key)
                    self.keys.remove(key)
                    continue
                    
                if key in self.temporarily_blocked_keys:
                    # Skip temporarily blocked keys
                    continue
                    
                # Validate the key before returning it
                if await self.validate_key(key):
                    return key
            
            # If we tried multiple keys and none worked, wait and try again
            print("All available keys failed validation, waiting 30 seconds...")
            await asyncio.sleep(30)
            return await self.get_key()

class FactionApiKeyRotator(ApiKeyRotator):
    def __init__(self, keys, faction_id):
        super().__init__(keys)
        self.faction_id = faction_id
        
    async def validate_key(self, key):
        """Validates a faction API key with retry logic."""
        if key in self.permanently_invalid_keys:
            return False
            
        current_time = time.time()
        if key in self.temporarily_blocked_keys:
            blocked_until = self.temporarily_blocked_keys[key]
            if current_time < blocked_until:
                return False
            else:
                del self.temporarily_blocked_keys[key]
        
        test_url = f"https://api.torn.com/faction/{self.faction_id}?selections=basic&key={key}"
        
        # Retry logic for network issues
        for attempt in range(3):
            try:
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                    async with session.get(test_url) as response:
                        if response.status == 504:
                            # Gateway timeout - temporary issue, try again after a delay
                            if attempt < 2:
                                wait_time = (attempt + 1) * 2
                                print(f"Faction key retry in {wait_time}s: {key[:5]}... - Status 504")
                                await asyncio.sleep(wait_time)
                                continue
                            else:
                                # After 3 failures, cool down this key
                                self.temporarily_blocked_keys[key] = current_time + 300
                                print(f"Faction key cooling down for 5min: {key[:5]}... - Persistent 504 errors")
                                return False
                                
                        if response.status != 200:
                            print(f"Faction key validation failed: {key[:5]}... - Status {response.status}")
                            self.temporarily_blocked_keys[key] = current_time + 120
                            return False
                            
                        result = await response.json()
                        if "error" in result:
                            error_code = result["error"].get("code")
                            
                            # Handle different error codes
                            if error_code == 5:  # Too many requests
                                cooldown_time = 60
                                self.temporarily_blocked_keys[key] = current_time + cooldown_time
                                print(f"Faction key rate limited: {key[:5]}... - Cooling down for {cooldown_time}s")
                                return False
                            elif error_code == 2:  # Invalid key
                                print(f"Faction key permanently invalid: {key[:5]}... - Error code {error_code}")
                                self.permanently_invalid_keys.add(key)
                                return False
                            elif error_code == 7:  # Incorrect access level
                                print(f"Faction key access level issue: {key[:5]}... - Error code {error_code}")
                                self.permanently_invalid_keys.add(key)
                                return False
                            else:
                                print(f"Faction key validation failed: {key[:5]}... - Error code {error_code}")
                                self.temporarily_blocked_keys[key] = current_time + 120
                                return False
                                
                        # Success!
                        return True
                        
            except asyncio.TimeoutError:
                # Connection timeout 
                if attempt < 2:
                    wait_time = (attempt + 1) * 2
                    print(f"Connection timeout, retrying faction key in {wait_time}s: {key[:5]}...")
                    await asyncio.sleep(wait_time)
                else:
                    self.temporarily_blocked_keys[key] = current_time + 180
                    print(f"Faction key cooling down for 3min: {key[:5]}... - Connection timeouts")
                    return False
            except Exception as e:
                print(f"Faction key validation error: {key[:5]}... - {str(e)}")
                self.temporarily_blocked_keys[key] = current_time + 120
                return False
                
        # If we get here, all retries failed
        return False

# Create rotator instances
key_rotator = ApiKeyRotator(api_keys)
fac1_key_rotator = FactionApiKeyRotator(fac1_api_keys, "fac1_id")
fac2_key_rotator = FactionApiKeyRotator(fac2_api_keys, "fac2_id")
fac3_key_rotator = FactionApiKeyRotator(fac3_api_keys, "fac3_id")

async def initialize_rotators():
    """Initialize all API key rotators asynchronously."""
    try:
        # Initialize in sequence to avoid overwhelming the API
        print("Initializing general key rotator...")
        await key_rotator.initialize()
        
        print("Initializing faction1 key rotator...")
        await fac1_key_rotator.initialize()
        
        print("Initializing faction key2 rotator...")
        await fac2_key_rotator.initialize()
        
        print("Initializing faction key3 rotator...")
        await fac3_key_rotator.initialize()
        
        print("All rotators initialized successfully")
    except Exception as e:
        print(f"Error during rotator initialization: {str(e)}")
        raise

# Status monitoring function
async def monitor_key_status():
    """Periodically monitor and report on key status"""
    while True:
        status = {
            "General": {
                "valid": len(key_rotator.valid_keys),
                "blocked": len(key_rotator.temporarily_blocked_keys),
                "invalid": len(key_rotator.permanently_invalid_keys)
            },
            "fac1": {
                "valid": len(fac1_key_rotator.valid_keys),
                "blocked": len(fac1_key_rotator.temporarily_blocked_keys),
                "invalid": len(fac1_key_rotator.permanently_invalid_keys)
            },
            "fac2": {
                "valid": len(fac2_key_rotator.valid_keys),
                "blocked": len(fac2_key_rotator.temporarily_blocked_keys),
                "invalid": len(fac2_key_rotator.permanently_invalid_keys)
            },
            "fac3": {
                "valid": len(fac3_key_rotator.valid_keys),
                "blocked": len(fac3_key_rotator.temporarily_blocked_keys),
                "invalid": len(fac3_key_rotator.permanently_invalid_keys)
            }
        }
        
        print("\n--- Key Status Report ---")
        for category, counts in status.items():
            print(f"{category}: {counts['valid']} valid, {counts['blocked']} cooling down, {counts['invalid']} invalid")
        
        # Try to recover keys from cooldown every 5 minutes
        await asyncio.sleep(300)

################################################ [SC2] Username Fetching Class ################################################

class UserProfileFetcher:
    def __init__(self):
        self.username_cache = {}

    async def get_user_name(self, userid):
        if userid in self.username_cache:
            return self.username_cache[userid]


        try:
            profile_info_api = f"https://api.torn.com/user/{userid}?selections=profile&key={await key_rotator.get_key()}"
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

################################################ [SC3] Bot Initialization Class ################################################
        
@client.event
async def on_ready():
    try:
        # Create tasks
        sync_task = client.tree.sync()
        init_task = initialize_rotators()
        client.loop.create_task(setup_recruitment_tracking())
        
        # Run tasks concurrently
        synced, _ = await asyncio.gather(sync_task, init_task)
        
        print("-----------------------")
        print(f"🔄 Synced {len(synced)} Commands")
        print(f"✅ API Keys Validated Successfully:")
        print(f"   General Keys: {len(key_rotator.valid_keys)}")
        print(f"   fac1 Keys: {len(fac1_key_rotator.valid_keys)}")
        print(f"   fac2 Keys: {len(fac2_key_rotator.valid_keys)}")
        print(f"   fac3 Keys: {len(fac3_key_rotator.valid_keys)}")
        print(f"📂 Working Directory: {os.getcwd()}")
        print("🟢 Bot Ready")
        print("-----------------------")
        
    except Exception as e:
        print("-----------------------")
        print("❌ Startup Error:")
        print(f"Error: {str(e)}")
        print("-----------------------")
        raise
    
################################################ [SC4] Organized Crimes 2.0 Successful Crimes Data  ################################################

@client.tree.command(name="oc2_payouts", description="Tracks items/cash gained from successful OC2.0 Results.")

@app_commands.describe(faction="Choose the Faction results to process")
@app_commands.choices(faction=[
    app_commands.Choice(name="fac1", value="fac1"),
    app_commands.Choice(name="fac2", value="fac2"),
    app_commands.Choice(name="fac3", value="fac3")])

@app_commands.describe(payout_type="Type of payout you would like to create")
@app_commands.choices(payout_type=[
    app_commands.Choice(name="PayPerCrime", value="PPC"),
    app_commands.Choice(name="EqualDistribution", value="Equal")])

@app_commands.describe(faction_cut="Percentage cut for the faction")
@app_commands.choices(faction_cut=[
    app_commands.Choice(name="0", value=0.0),
    app_commands.Choice(name="5%", value=0.05),
    app_commands.Choice(name="10%", value=0.1),
    app_commands.Choice(name="15%", value=0.15),
    app_commands.Choice(name="20%", value=0.2)
    ])

async def oc2_payouts(interaction: discord.Interaction, faction: str, starting_crime_id: int, payout_type: str, faction_cut: float):
    
    if interaction.guild.id != elemental_management_guild_id:
        await interaction.response.send_message("❌ This command is not available in this server.", ephemeral=True)
        return
    
    await interaction.response.defer() # Defer response while data processes to ensure connection doesn't timeout

    # Set Faction ID Configurtation #
    fac1_id = ""
    fac2_fac_id = ""
    fac3_fac_id = ""
    #################################

    # Get current date for payout
    import datetime
    payout_date = datetime.datetime.now().strftime("%Y-%m-%d")
    
    # Get calendar week
    calendar_week = datetime.datetime.now().strftime("%U")  # %U gives week number (00-53) with Sunday as first day
    # Convert to integer and ensure it has "CW" prefix
    calendar_week = f"CW{int(calendar_week)}"

    try:
        
        #Fetch data from the API for crime results and member list if the chosen faction was the faction1 name
        if faction == "faction1_name":
            url = f"https://api.torn.com/v2/faction/crimes?key={await fac1_key_rotator.get_key()}&cat=completed&offset=0"
            faction_members_url = f"https://api.torn.com/v2/faction/{fac1_id}/members?key={await fac1_key_rotator.get_key()}"
        #Fetch data from the API for crime results and member list if the chosen faction was faction2 name
        if faction == "faction2_name":  
            url = f"https://api.torn.com/v2/faction/crimes?key={await fac2_key_rotator.get_key()}&cat=completed&offset=0"
            faction_members_url = f"https://api.torn.com/v2/faction/{fac2_id}/members?key={await fac2_key_rotator.get_key()}"
       #Fetch data from the API for crime results and member list if the chosen faction was faction3 name
        if faction == "faction3_name":
            url = f"https://api.torn.com/v2/faction/crimes?key={await fac3_key_rotator.get_key()}&cat=completed&offset=0"
            faction_members_url = f"https://api.torn.com/v2/faction/{fac3_id}/members?key={await fac3_key_rotator.get_key()}"

        #Make a request using the url for both API urls   
        response = requests.get(url)
        members_response = requests.get(faction_members_url)
        
        #Print the status codes
        print("\n=== API Response Status ===")
        print(f"Crimes API Status: {response.status_code}")
        print(f"Members API Status: {members_response.status_code}")


        #If the status codes from the API responses are not 200, send error message to Discord as a followup for the defer
        if response.status_code != 200:
            await interaction.followup.send(f"Failed to fetch OC2.0 results. Status code: {response.status_code}")
            return
        if members_response.status_code != 200:
            await interaction.followup.send(f"Failed to fetch faction members. Status code: {members_response.status_code}")
            return

        #Save response data as JSON
        oc_result_data = response.json()
        members_data = members_response.json()
        faction_members = members_data.get("members", [])
        
        #Convert faction members list to a dictionary for easier lookup
        members_dict = {str(member['id']): member for member in faction_members}
        
        #Print debug and send a sample of 5 members from the member dictionary
        print("\n=== Faction Members Info ===")
        print(f"Number of faction members: {len(members_dict)}")
        print(f"Sample member IDs: {list(members_dict.keys())[:5]}")

        #Validate the response data structure
        if not oc_result_data or not isinstance(oc_result_data, dict):
            await interaction.followup.send("Invalid response format from the API.")
            return


        crimes_data = oc_result_data.get("crimes")

        if not crimes_data or not isinstance(crimes_data, list):
            await interaction.followup.send("No crimes data found in the API response.")
            return

        print(f"\n=== Crimes Data Overview ===")
        print(f"Total crimes found: {len(crimes_data)}")

        # Filter crimes based on starting_crime_id and success status
        filtered_crimes = [
            crime for crime in crimes_data 
            if crime.get("id", 0) >= starting_crime_id and crime.get("status") == "Successful"
        ]

        print(f"Crimes after ID and status filter: {len(filtered_crimes)}")

        if payout_type == "PPC":
            # Debug first crime
            if filtered_crimes:
                print("\n=== First Crime Sample ===")
                first_crime = filtered_crimes[0]
                print(json.dumps(first_crime, indent=2))

            ############################ Create an Excel File #################################
            #Use io.Bytes() to create space in memory to read and write files
            output = io.BytesIO()

            #Save the workbook as xlsx file, create the file entirely in memory
            workbook = xlsxwriter.Workbook(output, {'in_memory': True})

            #Create a new tab in the xlsx file
            worksheet = workbook.add_worksheet()

            #format the header, money and links
            header_format = workbook.add_format({'bold': True, 'align': 'center'})
            money_format = workbook.add_format({'num_format': '#,##0', 'align': 'center'})
            link_format = workbook.add_format({'color': 'blue', 'underline': True, 'align': 'center'})
            center_format = workbook.add_format({'align': 'center'})
            
            # Add formats for highlighting the starting crime ID row
            warning_format = workbook.add_format({
                'bg_color': '#FFEB9C',  # Light yellow background
                'font_color': '#9C6500',  # Dark amber font
                'align': 'center'
            })
            warning_money_format = workbook.add_format({
                'bg_color': '#FFEB9C',  # Light yellow background
                'font_color': '#9C6500',  # Dark amber font
                'num_format': '#,##0',
                'align': 'center'
            })
            warning_link_format = workbook.add_format({
                'bg_color': '#FFEB9C',  # Light yellow background
                'color': 'blue',
                'underline': True,
                'align': 'center'
            })

            #Define the headers list and iterate over them to write them to the xlsx sheet
            headers = ["Crime ID", "Crime Name", "Difficulty", "Money Reward", "Modifier Applied", "Modified Reward", "Faction Cut", "Payout"]
            for col, header in enumerate(headers):
                worksheet.write(0, col, header, header_format)


            ##### Process Crime Data #####
            row = 1
            max_participants = 0
            processed_crimes = 0  # Debug counter

            # Extract crime details with defaults #
            for crime in filtered_crimes:
                crime_id = crime.get("id", "Unknown")
                crime_name = crime.get("name", "Unknown")
                difficulty = crime.get("difficulty", 0)
                money_reward = crime.get("rewards", {}).get("money", 0)
                
                # Apply level-based modifiers
                modified_money_reward = money_reward
                modifier_text = "No Modifier"
                
                if difficulty == 6:
                    # Apply 170% modifier for level 6
                    modified_money_reward = money_reward * 1.7
                    modifier_text = "1.7"
                    print(f"Applying 170% modifier to level 6 crime: {money_reward} -> {modified_money_reward}")
                elif difficulty == 7:
                    # Apply 85% modifier for level 7
                    modified_money_reward = money_reward * 0.85
                    modifier_text = "0.85"
                    print(f"Applying 85% modifier to level 7 crime: {money_reward} -> {modified_money_reward}")
                
                # Debug the output #
                print(f"\n=== Processing Crime {crime_id} ===")
                print(f"Name: {crime_name}")
                print(f"Difficulty: {difficulty}")
                print(f"Original Money reward: {money_reward}")
                print(f"Modified Money reward: {modified_money_reward}")
                

                if money_reward <= 0:
                    print(f"Skipping crime {crime_id} due to no money reward")
                    continue

                participants = []
                print("\nSlot details:")
                for slot in crime.get("slots", []):
                    user_id = str(slot.get("user_id"))
                    print(f"Processing slot with user_id: {user_id}")
                    
                    if user_id in members_dict:
                        member_name = members_dict[user_id].get("name", f"[{user_id}]")
                        participants.append({
                            'id': user_id,
                            'name': member_name
                        })
                        print(f"Added participant: {member_name}")
                
                print(f"Found {len(participants)} participants")

                if not participants:
                    print(f"Skipping crime {crime_id} due to no participants")
                    continue

                # When processing each crime
                money_reward_after_cut = modified_money_reward * (1 - faction_cut)
                faction_cut_amount = modified_money_reward * faction_cut
                share_per_person = money_reward_after_cut / len(participants)
                
                # Determine if this is the starting crime ID
                is_starting_crime = (crime_id == starting_crime_id)
                
                # Choose the appropriate format based on whether this is the starting crime ID
                row_format = warning_format if is_starting_crime else center_format
                row_money_format = warning_money_format if is_starting_crime else money_format
                row_link_format = warning_link_format if is_starting_crime else link_format
                
                # Write crime details with appropriate format
                worksheet.write(row, 0, crime_id, row_format)
                worksheet.write(row, 1, crime_name, row_format)
                worksheet.write(row, 2, difficulty, row_format)
                worksheet.write(row, 3, money_reward, row_money_format)
                worksheet.write(row, 4, modifier_text, row_format)  # Add modifier text
                worksheet.write(row, 5, modified_money_reward, row_money_format)  # Add modified reward column
                worksheet.write(row, 6, faction_cut_amount, row_money_format)
                worksheet.write(row, 7, share_per_person, row_money_format)

                # Write participant names with payout links
                for col, participant in enumerate(participants, start=8):  # Start at column 8 for participants
                    payout_url = f"https://www.torn.com/factions.php?step=your#/tab=controls&addMoneyTo={participant['id']}&money={int(share_per_person)}"
                    worksheet.write_url(row, col, payout_url, row_link_format, participant['name'])

                max_participants = max(max_participants, len(participants))
                row += 1
                processed_crimes += 1

            print(f"\n=== Summary ===")
            print(f"Successfully processed {processed_crimes} crimes")
            print(f"Maximum participants in any crime: {max_participants}")

            # Write member column headers after we know the maximum number
            for i in range(max_participants):
                worksheet.write(0, i + 8, f"Member {i + 1}", header_format)  # Start at column 8 now

            # Adjust column widths
            worksheet.set_column(0, 0, 15)  # Crime ID
            worksheet.set_column(1, 1, 20)  # Crime Name
            worksheet.set_column(2, 2, 10)  # Difficulty
            worksheet.set_column(3, 3, 15)  # Money Reward
            worksheet.set_column(4, 4, 15)  # Modifier Applied
            worksheet.set_column(5, 5, 15)  # Modified Reward
            worksheet.set_column(6, 6, 15)  # Faction Cut
            worksheet.set_column(7, 7, 15)  # Payout
            worksheet.set_column(8, 8 + max_participants, 20)  # Member columns

            workbook.close()
            output.seek(0)

            await interaction.followup.send(
                file=discord.File(output, filename=f"{faction}_oc2_ppc_payouts_{calendar_week}.xlsx")
            )

        else:  # Equal Distribution
            if not members_dict:
                await interaction.followup.send("No faction members found.")
                return

            print("\n=== Equal Distribution Calculation ===")
            # Calculate total payout and per-member share
            total_payout = sum(
                crime.get("rewards", {}).get("money", 0) 
                for crime in filtered_crimes
            )

            
            # Apply faction cut
            total_rewards_after_cut = total_payout * (1 - faction_cut)
            faction_cut_amount = total_payout * faction_cut

            # Recalculate share per member
            total_members = len(members_dict)
            share_per_member = total_rewards_after_cut / total_members
            
            print(f"Total payout: {total_payout}")
            print(f"Members count: {total_members}")
            print(f"Share per member: {share_per_member}")

            # Create Excel file
            output = io.BytesIO()
            workbook = xlsxwriter.Workbook(output, {'in_memory': True})
            worksheet = workbook.add_worksheet()

            # Add formats
            header_format = workbook.add_format({'bold': True, 'align': 'center'})
            money_format = workbook.add_format({'num_format': '#,##0', 'align': 'center'})
            link_format = workbook.add_format({'color': 'blue', 'underline': True, 'align': 'center'})
            center_format = workbook.add_format({'align': 'center'})

            # Write headers
            headers = ["Member ID", "Member Name", "Payout", "Total Rewards", "Faction Cut", "Number of Members"]
            for col, header in enumerate(headers):
                worksheet.write(0, col, header, header_format)

            # Write member data with only one row for total rewards and members
            row = 1
            total_rewards_row = 1  # Keep track of the row to write total rewards and members
            
            for member_id, member_info in members_dict.items():
                payout_url = f"https://www.torn.com/factions.php?step=your#/tab=controls&addMoneyTo={member_id}&money={int(share_per_member)}"
                
                worksheet.write(row, 0, member_id, center_format)
                worksheet.write(row, 1, member_info.get("name", "Unknown"), center_format)
                worksheet.write_url(row, 2, payout_url, link_format, string=f"${share_per_member:,.0f}")
                
                # Write total rewards and members only in the first row
                if row == total_rewards_row:
                    worksheet.write(row, 3, total_rewards_after_cut, money_format)
                    worksheet.write(row, 4, faction_cut_amount, money_format)
                    worksheet.write(row, 5, total_members, center_format)
                        
                row += 1

            # Adjust column widths
            worksheet.set_column(0, 0, 15)  # Member ID
            worksheet.set_column(1, 1, 20)  # Member Name
            worksheet.set_column(2, 2, 20)  # Payout
            worksheet.set_column(3, 3, 20)  # Total Rewards
            worksheet.set_column(4, 4, 20)  # Faction Cut
            worksheet.set_column(5, 5, 20)  # Number of Members

            workbook.close()
            output.seek(0)

            await interaction.followup.send(
                file=discord.File(output, filename=f"{faction}_oc2_equal_distribution_{calendar_week}.xlsx")
            )

    except Exception as e:
        print(f"\n=== Error Details ===")
        print(f"Error type: {type(e)}")
        print(f"Error message: {str(e)}")
        await interaction.followup.send(f"An error occurred: {str(e)}")
        raise  # Re-raise the exception for logging purposes

################################################ [SC5] CE Rank Function ################################################

@client.tree.command(name="cerank", description="Provides a list of the latest CE Rankings")
async def cerank(interaction: discord.Interaction):

    if interaction.guild.id != elemental_management_guild_id:
        await interaction.response.send_message("❌ This command is not available in this server.", ephemeral=True)
        return
    
    

    await interaction.response.defer()
   
    
    
    try:
        rank_api_url = f"https://api.torn.com/faction/8706?selections=crimeexp&key={await carbon_key_rotator.get_key()}"
        name_api_url = f"https://api.torn.com/faction/8706?selections=basic&key={await key_rotator.get_key()}"

        response1 = requests.get(rank_api_url)
        response2 = requests.get(name_api_url)

        if response1.status_code == 200 and response2.status_code == 200:
            rank_data = json.loads(response1.text)["crimeexp"]
            name_data = json.loads(response2.text)["members"]

            # Create a new workbook and select the active worksheet
            wb = Workbook()
            ws = wb.active
            ws.title = "CE Rank List"

            # Add headers
            ws.append(["Rank", "Member Name", "Member ID"])

            # Add rank data to worksheet
            for rank, memid in enumerate(rank_data, start=1):
                member_info = name_data.get(str(memid))
                if member_info:
                    mem_name = member_info["name"]
                    ws.append([rank, mem_name, memid])

            # Save the workbook to a BytesIO object
            file_stream = BytesIO()
            wb.save(file_stream)
            file_stream.seek(0)

            # Create a discord.File object and send it
            file = discord.File(file_stream, filename=f"CE_Ranking_{current_date}.xlsx")
            await interaction.followup.send(file=file)

        else:
            await interaction.followup.send("Failed to retrieve data from the API.")

    except Exception as e:
        print(f"An error occurred: {e}")
        await interaction.followup.send("An error occurred while processing the request.")

################################## [SC6] NEW WARPAYOUTS #############################################

@client.tree.command(name="warpayouts", description="Calculates and sends payouts for war contributions")

@app_commands.describe(
    yourfaction="Choose the Faction results to process",
    enemyfactionid="ID of the enemy faction",
    total="Total amount to distribute as payouts",
    warweight="Weight for war hits",
    chainweight="Weight for chain hits",
    assistweight="Weight for assists",
    interruptweight="Weight for interrupts",
    lossweight="Weight for losses"
)
@app_commands.choices(yourfaction=[
    app_commands.Choice(name="fac1", value="fac1"),
    app_commands.Choice(name="fac2", value="fac2"),
    app_commands.Choice(name="fac3", value="fac3")])

async def warpayouts(
    interaction: discord.Interaction,
    yourfaction: str,
    enemyfactionid: int,
    total: int,
    warweight: float,
    chainweight: float,
    assistweight: float,
    interruptweight: float,
    lossweight: float
):
    #only allow command usage inside the management server
    if interaction.guild.id != elemental_management_guild_id:
        await interaction.response.send_message("❌ This command is not available in this server.", ephemeral=True)
        return
    
    await interaction.response.defer()
    await interaction.followup.send("🔄 Initializing war data processing...")

    try:
        FACTION_IDS = {
            "fac1": "fac1_id",
            "fac2": "fac2_id",
            "fac3": "fac3_id"
        }
        
        KEY_ROTATORS = {
            "fac1": fac1_key_rotator,
            "fac2": fac2_key_rotator,
            "fac3": fac3_key_rotator
        }

        faction_id = FACTION_IDS[yourfaction]
        key_rotator = KEY_ROTATORS[yourfaction]
        
        # Increased connection limit and optimized timeout
        connector = aiohttp.TCPConnector(limit=20)
        timeout = aiohttp.ClientTimeout(total=300)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            api_key = await key_rotator.get_key()
            last_30_days = int((datetime.now(timezone.utc) - timedelta(days=30)).timestamp())
            
            # Create tasks for parallel execution of initial API calls
            await interaction.edit_original_response(content="🔍 Fetching faction data...")
            
            tasks = [
                # Fetch members and ranked wars in parallel
                session.get(f"https://api.torn.com/faction/{faction_id}?key={api_key}&comment=TornAPI&selections=basic,members"),
                session.get(f"https://api.torn.com/faction/{faction_id}?key={api_key}&comment=TornAPI&selections=rankedwars")
            ]
            
            responses = await asyncio.gather(*tasks)
            
            # Process member data
            if responses[0].status != 200:
                await interaction.followup.send("Failed to fetch faction members.", ephemeral=True)
                return
                
            faction_data = await responses[0].json()
            if not faction_data:
                await interaction.followup.send("Received empty response from API when fetching members", ephemeral=True)
                return
            
            # Initialize all faction members in the contributions dictionary
            member_contributions = {}
            faction_members = faction_data.get("members", {})
            
            for member_id, member_info in faction_members.items():
                member_contributions[member_id] = {
                    'name': member_info.get("name", "Unknown"),
                    'war': 0,
                    'chain_hits': 0,
                    'assist': 0,
                    'interrupts': 0,
                    'overseas': 0,
                    'retaliation': 0,
                    'warlord': 0,
                    'group': 0,
                    'respect_gain': 0,
                    'respect_loss': 0,
                    'losses': 0
                }
                
            # Process ranked war data
            if responses[1].status != 200:
                await interaction.followup.send("Failed to fetch ranked war data.", ephemeral=True)
                return
                
            data = await responses[1].json()
            if not data:
                await interaction.followup.send("Received empty response from API", ephemeral=True)
                return
                
            ranked_war_data = data.get("rankedwars", {})

            war_info = next(
                (
                    (war["war"]["start"], war["war"]["end"])
                    for war in ranked_war_data.values()
                    if war["war"]["start"] >= last_30_days and str(enemyfactionid) in war.get("factions", {})
                ),
                (None, None)
            )
            
            if not all(war_info):
                await interaction.followup.send("No ranked wars found for specified faction.", ephemeral=True)
                return
                
            start_timestamp, end_timestamp = war_info
            await interaction.edit_original_response(content="📊 War timeframe identified. Fetching attack logs...")

            # Optimized attack fetching with rate limiting to respect API limits
            # Create a semaphore to limit concurrent API calls to 20 per key
            semaphore = asyncio.Semaphore(20)
            
            async def fetch_attacks(from_timestamp):
                try:
                    # Use semaphore to ensure we don't exceed API rate limits
                    async with semaphore:
                        api_key = await key_rotator.get_key()
                        async with session.get(
                            f"https://api.torn.com/v2/faction/attacks?key={api_key}&limit=100&sort=ASC&from={from_timestamp}&to={end_timestamp}"
                        ) as response:
                            if response.status != 200:
                                print(f"API error: Status {response.status} for timestamp {from_timestamp}")
                                return []
                            
                            result = await response.json()
                            attacks = result.get("attacks", [])
                            return attacks
                except Exception as e:
                    print(f"Error fetching attacks from {from_timestamp}: {e}")
                    return []

            await interaction.edit_original_response(content="⏳ Preparing to fetch attack logs...")
            
            all_attacks = []
            processed_ids = set()
            current_from = start_timestamp
            # Increased batch size for faster processing while respecting rate limits
            batch_size = 15
            batch_count = 0

            while True:
                try:
                    await interaction.edit_original_response(content=f"⚔️ Fetching attack batch #{batch_count+1}... (Current total: {len(all_attacks)} logs)")
                    
                    timestamps = [current_from + i for i in range(batch_size)]
                    attack_batches = await asyncio.gather(
                        *[fetch_attacks(ts) for ts in timestamps]
                    )
                    
                    batch_count += 1
                    
                    new_attacks = []
                    for batch in attack_batches:
                        for attack in batch:
                            if attack["id"] not in processed_ids:
                                processed_ids.add(attack["id"])
                                new_attacks.append(attack)
                    
                    if not new_attacks:
                        await interaction.edit_original_response(content=f"✅ All attack logs fetched! Found {len(all_attacks)} total logs.")
                        break
                        
                    all_attacks.extend(new_attacks)
                    
                    # Get the maximum timestamp from the batch
                    if new_attacks:
                        current_from = max(attack["started"] for attack in new_attacks) + 1
                    
                    # Update progress every batch for better tracking
                    await interaction.edit_original_response(content=f"⚔️ Processing attacks... ({len(all_attacks)} logs found, batch #{batch_count})")
                    
                except Exception as e:
                    error_msg = f"Error in batch #{batch_count}: {str(e)}"
                    print(error_msg)
                    await interaction.edit_original_response(content=f"⚠️ {error_msg}. Continuing with {len(all_attacks)} logs...")
                    # Try to continue with what we have
                    if all_attacks:
                        break
                    else:
                        await interaction.followup.send("Failed to fetch any attack logs. Please try again.", ephemeral=True)
                        return

            await interaction.edit_original_response(content=f"📊 Processing {len(all_attacks)} attack records...")
            
            # Pre-compute your faction ID as int for faster comparison
            your_faction_id_int = int(FACTION_IDS[yourfaction])
            
            # Process all attacks in a single loop (instead of two separate loops)
            for attack in all_attacks:
                if not isinstance(attack, dict):
                    continue

                # Process attacker
                attacker = attack.get("attacker", {})
                if isinstance(attacker, dict):
                    attacker_id = attacker.get("id")
                    attacker_faction_id = None
                    
                    if attacker.get("faction"):
                        faction = attacker["faction"]
                        if isinstance(faction, dict):
                            attacker_faction_id = faction.get("id")
                        elif isinstance(faction, str):
                            attacker_faction_id = faction
                    
                    # Process when attacker is from your faction
                    if attacker_faction_id == your_faction_id_int:
                        # Convert to string once for dictionary lookup
                        attacker_id_str = str(attacker_id)
                        
                        # Member should already exist from initialization, but just in case
                        if attacker_id_str not in member_contributions:
                            member_contributions[attacker_id_str] = {
                                'name': attacker.get("name", "Unknown"),
                                'war': 0,
                                'chain_hits': 0,
                                'assist': 0,
                                'interrupts': 0,
                                'overseas': 0,
                                'retaliation': 0,
                                'warlord': 0,
                                'group': 0,
                                'respect_gain': 0,
                                'respect_loss': 0,
                                'losses': 0
                            }

                        member = member_contributions[attacker_id_str]

                        # Track contributions
                        if attack.get("result") == "Lost":
                            member['losses'] += 1

                        modifiers = attack.get("modifiers", {})
                        
                        # Get defender faction ID once
                        defender = attack.get("defender", {})
                        defender_faction_id = None
                        if isinstance(defender, dict) and defender.get("faction"):
                            defender_faction = defender.get("faction")
                            if isinstance(defender_faction, dict):
                                defender_faction_id = defender_faction.get("id")
                        
                        if (attack.get("chain", 0) > 0 or (modifiers and modifiers.get('overseas', 0) > 1)) and defender_faction_id != enemyfactionid:
                            member['chain_hits'] += 1

                        if attack.get("is_ranked_war", False):
                            member['war'] += 1

                        if attack.get("result") == "Assist":
                            member['assist'] += 1

                        if attack.get("is_interrupted", False):
                            member['interrupts'] += 1

                        member['respect_gain'] += attack.get("respect_gain", 0)

                        # Process modifiers in one go
                        if isinstance(modifiers, dict):
                            member['overseas'] += 1 if modifiers.get('overseas', 0) > 1 else 0
                            member['retaliation'] += 1 if modifiers.get('retaliation', 0) > 1 else 0
                            
                            # Calculate this once instead of multiple times
                            total_hits = member['war'] + member['chain_hits']
                            warlord_mod = modifiers.get('warlord', 0)
                            group_mod = modifiers.get('group', 0)
                            
                            if warlord_mod:
                                member['warlord'] += warlord_mod * total_hits
                            if group_mod:
                                member['group'] += group_mod * total_hits
                
                # Process defender
                defender = attack.get("defender")
                if isinstance(defender, dict):
                    defender_id = defender.get("id")
                    defender_faction = defender.get("faction")
                    defender_faction_id = None
                    
                    if isinstance(defender_faction, dict):
                        defender_faction_id = defender_faction.get("id")
                    
                    if defender_faction_id == your_faction_id_int:
                        defender_id_str = str(defender_id)
                        
                        # Member should already exist, but check just in case
                        if defender_id_str not in member_contributions:
                            member_contributions[defender_id_str] = {
                                'name': defender.get("name", "Unknown"),
                                'war': 0,
                                'chain_hits': 0,
                                'assist': 0,
                                'interrupts': 0,
                                'overseas': 0,
                                'retaliation': 0,
                                'warlord': 0,
                                'group': 0,
                                'respect_gain': 0,
                                'respect_loss': 0,
                                'losses': 0
                            }
                        
                        # Track respect loss
                        member_contributions[defender_id_str]['respect_loss'] += attack.get("respect_gain", 0)

            # Calculate total weighted contributions with simplified formula
            await interaction.edit_original_response(content="💰 Calculating payouts...")
            
            # Pre-calculate weighted contribution for each member and store it
            for member_id, member in member_contributions.items():
                member['weighted_contribution'] = (
                    warweight * member['war'] +
                    chainweight * (member['chain_hits'] + member['overseas']) +
                    assistweight * member['assist'] +
                    interruptweight * member['interrupts'] +
                    lossweight * member['losses']
                )
            
            # Sum up for scaling factor
            total_weighted_contributions = sum(member['weighted_contribution'] for member in member_contributions.values())

            if total_weighted_contributions == 0:
                await interaction.followup.send("No valid contributions found.", ephemeral=True)
                return

            await interaction.edit_original_response(content="📝 Generating payout spreadsheet...")
            
            scaling_factor = total / total_weighted_contributions
            workbook = openpyxl.Workbook()
            sheet = workbook.active
            sheet.title = "War Payments"
            
            # Add header
            sheet.append([
                "Member Name", "Member ID", "War Hits", "Assists", "Chain Hits", "Interrupts",
                "Overseas", "Retaliation", "Losses", "Respect Gain", "Respect Loss", "Net Respect", "Payout", "Payout Links"
            ])

            # Sort members by weighted contribution (already calculated)
            sorted_members = sorted(
                member_contributions.items(),
                key=lambda x: x[1]['weighted_contribution'],
                reverse=True
            )

            # Prepare all rows at once
            for member_id, member_info in sorted_members:
                # Calculate payout directly from weighted contribution
                payout = int(scaling_factor * member_info['weighted_contribution'])
                
                # Calculate net respect once
                net_respect = member_info['respect_gain'] - member_info['respect_loss']
                payment_url = f"https://www.torn.com/factions.php?step=your#/tab=controls&addMoneyTo={member_id}&money={payout}"

                sheet.append([
                    member_info['name'],
                    member_id,
                    member_info['war'],
                    member_info['assist'],
                    member_info['chain_hits'],
                    member_info['interrupts'],
                    member_info['overseas'],
                    member_info['retaliation'],
                    member_info['losses'],
                    member_info['respect_gain'],
                    member_info['respect_loss'],
                    net_respect,
                    payout,
                    payment_url
                ])

                hyperlink_cell = sheet.cell(row=sheet.max_row, column=sheet.max_column)
                hyperlink_cell.hyperlink = payment_url
                hyperlink_cell.value = "Click here"
                hyperlink_cell.style = "Hyperlink"

            # Get enemy faction name for filename
            api_key = await key_rotator.get_key()
            async with session.get(
                f"https://api.torn.com/v2/faction/{enemyfactionid}/basic?key={api_key}"
            ) as response:
                fac_name = "Unknown Faction"
                if response.status == 200:
                    data = await response.json()
                    fac_name = data.get("basic", {}).get("name", fac_name)

            # Save file
            file_stream = BytesIO()
            workbook.save(file_stream)
            file_stream.seek(0)

            formatted_date = datetime.fromtimestamp(end_timestamp).strftime("%d-%m-%y")
            filename = f"{fac_name}_War_Payouts_{formatted_date}.xlsx"

            await interaction.edit_original_response(content="✅ Processing complete. Uploading file...")
            await interaction.followup.send(
                file=discord.File(fp=file_stream, filename=filename),
                content="**Payout Links Finalized**"
            )

    except Exception as e:
        print(f"An error occurred: {e}\n{traceback.format_exc()}")
        await interaction.followup.send("An error occurred while processing the command.", ephemeral=True)

################################################ [SC7] Player Graphs - Check Player Graph ################################################

@client.tree.command(name="playergraph", description="Generates a Graphical report based on a player ID covering a specified duration of days")
@app_commands.describe(stat="Stats to choose from")
@app_commands.choices(stat=[
    discord.app_commands.Choice(name="Xanax Taken", value="xantaken"),
    discord.app_commands.Choice(name="Energy Refills", value="refills"),
    discord.app_commands.Choice(name="Nerve Refills", value="nerverefills"),                   
    discord.app_commands.Choice(name="Ranked War Hits", value="rankedwarhits"),                  
    discord.app_commands.Choice(name="Retaliations", value="retals"),                    
    discord.app_commands.Choice(name="Overdoses", value="overdosed"),                     
    discord.app_commands.Choice(name="Energy Drinks", value="energydrinkused"),
    discord.app_commands.Choice(name="Alcohol Used", value="alcoholused"),                     
    discord.app_commands.Choice(name="Stat Enhancers Used", value="statenhancersused"),
    discord.app_commands.Choice(name="Money Mugged", value="moneymugged"),                     
])

async def playergraph(interaction: discord.Interaction, userid: int, days: int, stat: discord.app_commands.Choice[str]):



    if (
        interaction.guild
        and interaction.guild.id == elemental_family_guild_id
        and interaction.channel.id not in allowed_channel_ids
        ):

        await interaction.response.send_message("❌ This command is not available in this channel\n"
                                                "Please use the dedicated bot command channel", ephemeral=True)
        return
    
    await interaction.response.defer(ephemeral=True)
    
    # Stats options
    stats = {
        "xantaken": "Xanax Taken",
        "refills": "Energy Refills",
        "nerverefills": "Nerve Refills",
        "rankedwarhits": "Ranked War Hits",
        "retals": "Retaliations",
        "overdosed": "Overdoses",
        "energydrinkused": "Energy Drinks",
        "alcoholused": "Alcohol Used",
        "statenhancersused": "Stat Enhancers Used",
        "moneymugged": "Money Mugged"
    }

    
    try:
        # Calculate the start and end dates
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        # Generate equally spaced dates between start and end dates
        dates = [start_date + timedelta(days=i * (days / 9)) for i in range(9)]  # Generate 10 dates

        # Fetch member name (assuming it's constant over the specified duration)
        member_names_api = f"https://api.torn.com/user/{userid}?selections=basic&key={await key_rotator.get_key()}"
        member_names_response = requests.get(member_names_api)
        
        if member_names_response.status_code == 200:
            member_names = json.loads(member_names_response.text)
            name = member_names.get("name")
        else:
            name = "Unknown"

        # Initialize empty dictionary to store stats data
        stat_data = {stat.value: []}
        standard_data = []  # Store standard values
        increment_2_5_data = []
        increment_3_data = []

        await interaction.followup.send("*Please wait for the chart to generate before sending another command...*", ephemeral=True)

        # Make API calls for each date and process the data
        for date in dates:  # Loop through all dates
            timestamp = int(date.timestamp())
            chosen_stat_value = stat.value
            api_key = "api_key"
            
            api_url = f"https://api.torn.com/user/{userid}?selections=personalstats&stat={chosen_stat_value},overdosed&timestamp={timestamp}&key={api_key}"
            #api_url = f"https://api.torn.com/user/{userid}?selections=personalstats&stat={chosen_stat_value},overdosed&timestamp={timestamp}&key={await key_rotator.get_key()}"
            response = requests.get(api_url)

            if response.status_code == 200:
                report = json.loads(response.text)
                personal_stats = report.get("personalstats")
                stat_value = int(personal_stats.get(chosen_stat_value, 0)) if personal_stats else 0
                stat_data[stat.value].append(stat_value)
            
            else:
                print("API Error: ", response.status_code)

        # Fetch the most recent data point and add the current time to dates
        dates.append(end_date)  # Add the end_date to dates list

        end_data_url = f"https://api.torn.com/user/{userid}?selections=personalstats&key={api_key}"
        #end_data_url = f"https://api.torn.com/user/{userid}?selections=personalstats&key={await key_rotator.get_key()}"
        end_response = requests.get(end_data_url)
        
        if end_response.status_code == 200:
            end_report = json.loads(end_response.text)
            personal_stats = end_report.get("personalstats")
            stat_value = int(personal_stats.get(stat.value, 0)) if personal_stats else 0
            stat_data[stat.value].append(stat_value)
        else:
            print("API Error: ", end_response.status_code)

        # Set the increment value for the standard lines
        if stat.value == "xantaken":
            stat_standard_increment = 2 * days  # Assuming 2 Xanax per day is the standard
            stat_mid_increment = 2.5 * days
            stat_high_increment = 3 * days

            print("2 xan avg:", stat_standard_increment)
            print("2.5 xan avg:", stat_mid_increment)
            print("3 xan avg:", stat_high_increment)
        
        elif stat.value == "refills":
            stat_standard_increment = 0.75 * days  # Assuming 0.75 Energy Refills per day is the standard
        
        else:
            stat_standard_increment = 0  # Set to 0 for other stats

        # Correct calculations for the standard, 2.5, and 3 increment values
        if stat.value in ["xantaken", "refills"]:
            initial_stat_value = stat_data[stat.value][0]  # Initial value from member's data

            # Calculate expected final values
            expected_final_value = initial_stat_value + stat_standard_increment
            expected_2_5_final_value = initial_stat_value + stat_mid_increment
            expected_3_final_value = initial_stat_value + stat_high_increment

            # Populate standard_data, increment_2_5_data, and increment_3_data lists
            for i in range(len(dates)):
                proportion = i / (len(dates) - 1)  # Correct the proportion calculation
                standard_data.append(initial_stat_value + (expected_final_value - initial_stat_value) * proportion)
                increment_2_5_data.append(initial_stat_value + (expected_2_5_final_value - initial_stat_value) * proportion)
                increment_3_data.append(initial_stat_value + (expected_3_final_value - initial_stat_value) * proportion)

            print("Standard Data: ", standard_data)
            print("Increment 2.5 Data: ", increment_2_5_data)
            print("Increment 3 Data: ", increment_3_data)

        # Plot line chart for the specified stat
        plt.figure(facecolor='dimgray')  # Create a new figure
        plt.gca().set_facecolor('dimgray')  # Set background color
        plt.plot(dates, stat_data[stat.value], marker='o', linestyle='-', color='lightcoral', label=stats[stat.value])  # Plot the data

        # If stat is "Xanax Taken" or "Energy Refills", plot the standard lines
        if stat.value in ["xantaken", "refills"]:
            plt.plot(dates, increment_3_data, linestyle='--', color='red', label="3 Xanax Daily")
            plt.plot(dates, increment_2_5_data, linestyle='--', color='purple', label="2.5 Xanax Daily")
            plt.plot(dates, standard_data, linestyle='--', color='blue', label="2 Xanax Daily")

        plt.xlabel('Date')
        plt.ylabel(stats[stat.value])
        plt.title(f"{name} [{userid}] \n{stats[stat.value]}\n Last {days} Days")
        plt.grid(True)
        plt.xticks(rotation=45)  # Rotate x-axis labels
        plt.tight_layout()
        plt.gca().yaxis.set_major_locator(MaxNLocator(integer=True))  # Set y-axis ticks to integers
        plt.legend()  # Show legend
        chart_buffer = BytesIO()
        plt.savefig(chart_buffer, format='png')
        chart_buffer.seek(0)
        

        await interaction.channel.send(file=discord.File(chart_buffer, filename=f'{chosen_stat_value}_chart.png'))

    except Exception as e:
        print(f"An error occurred: {e}")

################################################ [SC8] Playerinfo - Check Player Personal Stats ################################################
    
    # Pagination view with buttons for different time periods
class PlayerInfoView(ui.View):
    def __init__(self, userid: int):
        super().__init__(timeout=None)  # No timeout
        self.userid = userid
        self.current_page = 0  # 0 = 30 days, 1 = 60 days, 2 = 90 days, 3 = 180 days, 4 = 365 days
        self.pages = [30, 60, 90, 180, 365]  # Available day options
        self.cached_embeds = {}  # Store cached embeds for each time period
        
        # Add buttons manually
        self.left_button = ui.Button(label="30 Days", style=discord.ButtonStyle.primary, emoji="⬅️")
        self.left_button.callback = self.left_button_callback
        
        self.right_button = ui.Button(label="60 Days", style=discord.ButtonStyle.primary, emoji="➡️")
        self.right_button.callback = self.right_button_callback
        
        # Add buttons to view
        self.add_item(self.left_button)
        self.add_item(self.right_button)
    
    
    async def _change_page(self, interaction: discord.Interaction, is_left: bool):
        """
        Generic method to handle page changes for both left and right buttons
        
        :param interaction: The interaction that triggered the page change
        :param is_left: True if left button was clicked, False if right button
        """
        try:
            # Acknowledge the interaction
            await interaction.response.defer()

            # Determine page change logic
            if is_left:
                # Left button logic (going backwards)
                if self.current_page == 0:  # If on 30 days
                    self.current_page = 4  # Go to 365 days
                else:
                    self.current_page -= 1
            else:
                # Right button logic (going forwards)
                if self.current_page == 4:  # If on 365 days
                    return  # Do nothing if on last page
                
                self.current_page += 1
            
            # Use cached embed if available, otherwise generate it
            if self.pages[self.current_page] in self.cached_embeds:
                embed = self.cached_embeds[self.pages[self.current_page]]
            else:
                # Generate the embed without status updates
                embed = await get_player_info(interaction, self.userid, self.pages[self.current_page], show_status=False)
                # Cache the embed
                self.cached_embeds[self.pages[self.current_page]] = embed
            
            # Update button labels and states
            self.update_buttons()
            
            # Edit the message with the new embed
            await self.message.edit(embed=embed, view=self)
            
            # Send a follow-up ephemeral message if needed
            await interaction.followup.send(f"Switched to {self.pages[self.current_page]} day report", ephemeral=True)
        
        except Exception as e:
            print(f"Error in _change_page: {e}")
            # Optionally, send an error message
            try:
                await interaction.followup.send(f"An error occurred: {e}", ephemeral=True)
            except:
                pass
    
    async def left_button_callback(self, interaction: discord.Interaction):
        await self._change_page(interaction, is_left=True)
    
    async def right_button_callback(self, interaction: discord.Interaction):
        await self._change_page(interaction, is_left=False)
    
    def update_buttons(self):
        # Update the button labels and states based on current page
        # Update the left button (previous)
        left_labels = ["365 Days", "30 Days", "60 Days", "90 Days", "180 Days"]
        self.left_button.label = left_labels[self.current_page]
        
        # Update the right button (next)
        right_labels = ["60 Days", "90 Days", "180 Days", "365 Days", "365 Days"]
        self.right_button.label = right_labels[self.current_page]
        
        # Disable right button on last page
        self.right_button.disabled = (self.current_page == 4)


@client.tree.command(name="playerinfo", description="Generates a report for a player ID (default: last 30 days)")
async def playerinfo(interaction: discord.Interaction, userid: int):
    await interaction.response.defer()

    if (
        interaction.guild
        and interaction.guild.id == elemental_family_guild_id
        and interaction.channel.id not in allowed_channel_ids
    ):
        await interaction.followup.send(
            "❌ This command is not available in this channel\n"
            "Please use the dedicated bot command channel", 
            ephemeral=True
        )
        return
    
    # Default to 30 days
    embed = await get_player_info(interaction, userid, 30, show_status=True)
    
    # Send the embed with buttons if it was successfully generated
    if embed:
        # Create the view with pagination buttons
        view = PlayerInfoView(userid)
        # Cache the first embed
        view.cached_embeds[30] = embed
        # Set initial button labels
        view.update_buttons()
        message = await interaction.followup.send(embed=embed, view=view)
        view.message = message  # Store message reference for button updates


async def get_player_info(interaction: discord.Interaction, userid: int, days: int, show_status: bool = True):
    
    try:
        today = int(time.time())
        days_selected = int(time.time()) - (days * 24 * 3600)

        days_selected_api = f"https://api.torn.com/user/{userid}?selections=personalstats&stat=xantaken,refills,nerverefills,rankedwarhits,retals,overdosed,energydrinkused,alcoholused,networth,statenhancersused&timestamp={days_selected}&key={await key_rotator.get_key()}"
        days_selected_api_2 = f"https://api.torn.com/user/{userid}?selections=personalstats&stat=useractivity,attackswon,attackslost,attacksdraw,attacksassisted,yourunaway,dumpsearches&timestamp={days_selected}&key={await key_rotator.get_key()}"
        current_day_api = f"https://api.torn.com/user/{userid}?selections=personalstats&stat=xantaken,refills,nerverefills,rankedwarhits,retals,overdosed,energydrinkused,alcoholused,networth,statenhancersused&key={await key_rotator.get_key()}"
        current_day_api_2 = f"https://api.torn.com/user/{userid}?selections=personalstats&stat=useractivity,attackswon,attackslost,attacksdraw,attacksassisted,yourunaway,dumpsearches&key={await key_rotator.get_key()}"
        profile_info_api = f"https://api.torn.com/user/{userid}?selections=profile&key={await key_rotator.get_key()}"

        days_selected_response = requests.get(days_selected_api)
        days_selected_response_2 = requests.get(days_selected_api_2)
        current_day_response = requests.get(current_day_api)
        current_day_response_2 = requests.get(current_day_api_2)
        profile_info_response = requests.get(profile_info_api)

        
        if (days_selected_response.status_code == 200 and 
            days_selected_response_2.status_code == 200 and 
            current_day_response.status_code == 200 and 
            current_day_response_2.status_code == 200 and 
            profile_info_response.status_code == 200):

            days_selected_report = json.loads(days_selected_response.text)
            days_selected_report_2 = json.loads(days_selected_response_2.text)
            current_day_report = json.loads(current_day_response.text)
            current_day_report_2 = json.loads(current_day_response_2.text)
            profile_info = json.loads(profile_info_response.text)

            
            # Check for presence of 'personalstats'
            if "personalstats" not in current_day_report:
                print("Error: 'personalstats' not in current_day_report")
                return
            if "personalstats" not in current_day_report_2:
                print("Error: 'personalstats' not in current_day_report_2")
                return

            # Grab the member name and save it as a variable
            name = profile_info["name"]
            faction = profile_info["faction"]["faction_name"]

            # Setup the variables for the first set of personal stats from the amount of days selected
            days_selected_xanax_taken = days_selected_report["personalstats"].get("xantaken", 0)
            days_selected_nerve_refills = days_selected_report["personalstats"].get("nerverefills", 0)
            days_selected_energy_refills = days_selected_report["personalstats"].get("refills", 0)
            days_selected_rw_hits = days_selected_report["personalstats"].get("rankedwarhits", 0)
            days_selected_overdoses = days_selected_report["personalstats"].get("overdosed", 0)
            days_selected_alcohol = days_selected_report["personalstats"].get("alcoholused", 0)
            days_selected_retals = days_selected_report["personalstats"].get("retals", 0)
            days_selected_networth = days_selected_report["personalstats"].get("networth", 0)
            days_selected_energy_drinks = days_selected_report["personalstats"].get("energydrinkused", 0)
            days_selected_stat_enhancers = days_selected_report["personalstats"].get("statenhancersused", 0)
            days_selected_attacks_won = days_selected_report_2["personalstats"].get("attackswon", 0)
            days_selected_attacks_lost = days_selected_report_2["personalstats"].get("attackslost", 0)
            days_selected_attacks_draw = days_selected_report_2["personalstats"].get("attacksdraw", 0)
            days_selected_attacks_assisted = days_selected_report_2["personalstats"].get("attacksassisted", 0)
            days_selected_your_runaway = days_selected_report_2["personalstats"].get("yourunaway", 0)
            days_selected_dump_searches = days_selected_report_2["personalstats"].get("dumpsearches", 0)
            days_selected_activity = days_selected_report_2["personalstats"].get("useractivity", 0)

            # Setup variables for current personal stats
            current_xanax_taken = current_day_report["personalstats"].get("xantaken", 0)
            current_nerve_refills = current_day_report["personalstats"].get("nerverefills", 0)
            current_energy_refills = current_day_report["personalstats"].get("refills", 0)
            current_rw_hits = current_day_report["personalstats"].get("rankedwarhits", 0)
            current_overdoses = current_day_report["personalstats"].get("overdosed", 0)
            current_alcohol = current_day_report["personalstats"].get("alcoholused", 0)
            current_retals = current_day_report["personalstats"].get("retals", 0)
            current_networth = current_day_report["personalstats"].get("networth", 0)
            current_energy_drinks = current_day_report["personalstats"].get("energydrinkused", 0)
            current_stat_enhancers = current_day_report["personalstats"].get("statenhancersused", 0)
            current_attacks_won = current_day_report_2["personalstats"].get("attackswon", 0)
            current_attacks_lost = current_day_report_2["personalstats"].get("attackslost", 0)
            current_attacks_draw = current_day_report_2["personalstats"].get("attacksdraw", 0)
            current_attacks_assisted = current_day_report_2["personalstats"].get("attacksassisted", 0)
            current_your_runaway = current_day_report_2["personalstats"].get("yourunaway", 0)
            current_dump_searches = current_day_report_2["personalstats"].get("dumpsearches", 0)
            current_activity = current_day_report_2["personalstats"].get("useractivity", 0)


            # Setup variables for subtracting the difference between current and days selected results
            difference_xanax = current_xanax_taken - days_selected_xanax_taken
            difference_nerve_refills = current_nerve_refills - days_selected_nerve_refills
            difference_energy_refills = current_energy_refills - days_selected_energy_refills
            difference_rw_hits = current_rw_hits - days_selected_rw_hits
            difference_overdoses = current_overdoses - days_selected_overdoses
            difference_alcohol = current_alcohol - days_selected_alcohol
            difference_retals = current_retals - days_selected_retals
            difference_energy_drinks = current_energy_drinks - days_selected_energy_drinks
            difference_stat_enhancers = current_stat_enhancers - days_selected_stat_enhancers
            difference_networth = current_networth - days_selected_networth
            
            #Setup variables for subtracting the difference between current and days selected results
            attacks_won = current_attacks_won - days_selected_attacks_won
            attacks_lost = current_attacks_lost - days_selected_attacks_lost
            attacks_draw = current_attacks_draw - days_selected_attacks_draw
            attacks_assisted = current_attacks_assisted - days_selected_attacks_assisted
            escapes = current_your_runaway - days_selected_your_runaway
            dump_searches = current_dump_searches - days_selected_dump_searches

            
            
            #if networth is greater than 0 add up arrow, else add down arrow
            if difference_networth > 0:
                formatted_networth = "${:,} 🔼".format(difference_networth)
            else:
                formatted_networth = "${:,} 🔽".format(difference_networth)

            #get difference activity and calculate it
            difference_activity = current_activity - days_selected_activity
            active_minutes = difference_activity / 60
            active_hours = round(active_minutes / 60, 2)


            avg_xanax = round(difference_xanax / days, 2)

            overdose_adjustment = difference_overdoses * 2
            adjusted_xanax = overdose_adjustment + difference_xanax
            adjusted_average = round(adjusted_xanax / days, 2)
            
            avg_nerve_refills = round(difference_nerve_refills / days, 2)
            avg_energy_refills = round(difference_energy_refills / days, 2)

            #calculate all the energy output from not training
            energy_spent_attacks = attacks_won + attacks_lost + attacks_assisted + attacks_draw + escapes * 25
            energy_spent_dump = dump_searches * 5
            total_energy_out = energy_spent_attacks + energy_spent_dump
            
            #calculate the energy input
            energy_gained_refills = difference_energy_refills * 150
            energy_gained_xanax = adjusted_xanax * 250 
            natural_energy_gained = days * 630 #Assuming 8 hours of sleep, natural energy = 30e * 16hr + 150
            total_energy_in = energy_gained_refills + energy_gained_xanax + natural_energy_gained

            #subtract the energy output from the energy input to find estimated energy spent in gym
            difference_energy = total_energy_in - total_energy_out
            avg_daily_energy = difference_energy / days


            print(f"difference xanax: {difference_xanax}")
            print(f"days selected: {days}")
            print(f"avg xanax: {avg_xanax}")

            message_link = f"https://www.torn.com/messages.php#/p=compose&XID={userid}"
            message = "Message"
            message_markdown = f"[{message}]({message_link})"

            stats_link = f"https://www.torn.com/personalstats.php?ID={userid}&stats=useractivity&from=1%20month"
            stats = "View All Stats"
            stats_markdown = f"[{stats}]({stats_link})"

            profile_link = f"https://www.torn.com/profiles.php?XID={userid}"
            profile = "Profile"
            profile_markdown = f"[{profile}]({profile_link})"
           
            # Fetch spy stats
            spy_stats = await fetch_spy_stats(userid)

            strength = spy_stats["strength"]
            defense = spy_stats["defense"]
            speed = spy_stats["speed"]
            dexterity = spy_stats["dexterity"]
            total = spy_stats["total"]
            
            if interaction.guild.id == elemental_family_guild_id:
                
                embed = discord.Embed(
                    colour=discord.Colour.blue(),
                    description=(
                        f"**PERSONAL STATS**\n"
                        f"• Xanax Taken: {adjusted_xanax}   ({adjusted_average})\n"
                        f"• Energy Refills: {difference_energy_refills}\n"
                        f"• Nerve Refills: {difference_nerve_refills}\n"
                        f"• Overdoses: {difference_overdoses}\n"
                        f"• Alcohol Used: {difference_alcohol}\n"
                        f"• Energy Drinks Used: {difference_energy_drinks}\n"
                        f"• Stat Enhancers Used: {difference_stat_enhancers}\n"
                        f"• Retals Claimed: {difference_retals}\n"
                        f"• Ranked War Hits: {difference_rw_hits}\n"
                        f"• Active Hours: {active_hours}\n"
                        f"• Networth Change: {formatted_networth}\n\n"
                    ),
                    title=f"{name} [{userid}]  •  {faction}\nLast {days} Days"
                )

                embed.set_footer(text="Xanax adjusted for overdoses")
                return embed

            # Embed with spy report (only sent if inside elemental_management_guild_id)
            embed = discord.Embed(
                colour=discord.Colour.blue(),
                description=(
                    f"**PERSONAL STATS**\n"
                    f"• Xanax Taken: {adjusted_xanax}   ({adjusted_average})\n"
                    f"• Energy Refills: {difference_energy_refills}\n"
                    f"• Nerve Refills: {difference_nerve_refills}\n"
                    f"• Overdoses: {difference_overdoses}\n"
                    f"• Alcohol Used: {difference_alcohol}\n"
                    f"• Energy Drinks Used: {difference_energy_drinks}\n"
                    f"• Stat Enhancers Used: {difference_stat_enhancers}\n"
                    f"• Retals Claimed: {difference_retals}\n"
                    f"• Ranked War Hits: {difference_rw_hits}\n"
                    f"• Active Hours: {active_hours}\n"
                    f"• Networth Change: {formatted_networth}\n\n"
                    f"**SPY REPORT**\n"
                    f"• Strength: {strength}\n"
                    f"• Defense: {defense}\n"
                    f"• Speed: {speed}\n"
                    f"• Dexterity: {dexterity}\n"
                    f"• Total: {total}\n\n"
                    f"[Message]({message_link})  •  "
                    f"[View All Stats]({stats_link})  •  "
                    f"[Profile]({profile_link})"
                ),
                title=f"{name} [{userid}]  •  {faction}\nLast {days} Days"
            )

            embed.set_footer(text=(
                f"Xanax adjusted for overdoses\n"
                f"Spy last updated: {spy_stats['spy_report_date']}"
            ))

            # Removed ALL status update messages
            return embed

    except Exception as e:
        print(f"An error occurred: {e}")
        # Removed status update message here too
        return None
    
    async def left_button_callback(self, interaction: discord.Interaction):
        await self._change_page(interaction, is_left=True)
    
    async def right_button_callback(self, interaction: discord.Interaction):
        await self._change_page(interaction, is_left=False)
    
    def update_buttons(self):
        # Update the button labels and states based on current page
        # Update the left button (previous)
        left_labels = ["365 Days", "30 Days", "60 Days", "90 Days", "180 Days"]
        self.left_button.label = left_labels[self.current_page]
        
        # Update the right button (next)
        right_labels = ["60 Days", "90 Days", "180 Days", "365 Days", "365 Days"]
        self.right_button.label = right_labels[self.current_page]
        
        # Disable right button on last page
        self.right_button.disabled = (self.current_page == 4)

 
################################################ [SC9] Top 10 Tables ################################################

async def save_to_excel(table_data, fac_name, chosen_stat, days):
    
    # Sanitize faction name for valid Excel sheet title
    fac_name = re.sub(r'[\\/*?:"<>|]', "", fac_name)
    
    # Sort the table data
    if chosen_stat == "xantaken":
        table_data.sort(key=lambda x: x[3], reverse=True)
    else:
        table_data.sort(key=lambda x: x[2], reverse=True)

    # Create workbook
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = f"{fac_name} Stats"

    # Add headers
    headers = ["Rank", "Name", "ID", f"Total {chosen_stat}", f"Average {chosen_stat}"]
    worksheet.append(headers)

    # Add data
    for rank, (member_info, difference_value, average_value, adjusted_xanax, adjusted_average) in enumerate(table_data, start=1):
        member_name, member_id = member_info.split(" [")
        member_id = member_id[:-1]  # Remove trailing "]"

        if chosen_stat == "xantaken":
            row = [rank, member_name, member_id, adjusted_xanax, adjusted_average]
        else:
            row = [rank, member_name, member_id, difference_value, average_value]
        
        worksheet.append(row)

    # Save file
    file_name = f"{fac_name}_Full_Report_{chosen_stat}_Last_{days}_Days.xlsx"
    workbook.save(file_name)
    return file_name


async def fetch_member_data(session, member_id, chosen_stat, days_selected, key_rotator):
    """Fetch a member's data while respecting API rate limits."""
    async with semaphore:  # Limits the number of concurrent requests
        try:
            key = await key_rotator.get_key()
            days_selected_api = (
                f"https://api.torn.com/user/{member_id}?selections=personalstats"
                f"&stat={chosen_stat},overdosed&timestamp={days_selected}&key={key}"
            )
            current_day_api = (
                f"https://api.torn.com/user/{member_id}?selections=personalstats"
                f"&stat={chosen_stat},overdosed&key={key}"
            )

            async with session.get(days_selected_api) as days_selected_response, session.get(current_day_api) as current_day_response:
                if days_selected_response.status == 200 and current_day_response.status == 200:
                    days_selected_report = await days_selected_response.json()
                    current_day_report = await current_day_response.json()

                    days_selected_value = days_selected_report["personalstats"].get(chosen_stat, 0)
                    days_selected_overdosed = days_selected_report["personalstats"].get("overdosed", 0)
                    current_day_value = current_day_report["personalstats"].get(chosen_stat, 0)
                    current_day_overdosed = current_day_report["personalstats"].get("overdosed", 0)

                    difference_value = current_day_value - days_selected_value
                    difference_overdose = current_day_overdosed - days_selected_overdosed

                    return {
                        "member_id": member_id,
                        "difference_value": difference_value,
                        "difference_overdose": difference_overdose
                    }
                else:
                    return None
        except Exception as e:
            print(f"Error fetching data for member {member_id}: {e}")
            return None


@client.tree.command(name="factiontable", description="Generates a top 10 table for a stat of all faction members covering a specified duration of days")
@app_commands.describe(stat="Stats to choose from")
@app_commands.choices(stat=[
    app_commands.Choice(name="Xanax Taken", value="xantaken"),
    app_commands.Choice(name="Energy Refills", value="refills"),
    app_commands.Choice(name="Hours Active", value="useractivity"),
    app_commands.Choice(name="Nerve Refills", value="nerverefills"),                   
    app_commands.Choice(name="Ranked War Hits", value="rankedwarhits"),                  
    app_commands.Choice(name="Retaliations", value="retals"),                    
    app_commands.Choice(name="Overdoses", value="overdosed"),                     
    app_commands.Choice(name="Energy Drinks", value="energydrinkused"),
    app_commands.Choice(name="Alcohol Used", value="alcoholused"),                     
    app_commands.Choice(name="Stat Enhancers Used", value="statenhancersused"),
    app_commands.Choice(name="Vicodin Taken", value="victaken"),
])
@app_commands.describe(ranktype="Top or Bottom Ranking")
@app_commands.choices(ranktype=[
    app_commands.Choice(name="Top", value="Top"),
    app_commands.Choice(name="Bottom", value="Bottom"),
])
@app_commands.checks.cooldown(1, 300, key=lambda i: (i.user.id))  # 300 seconds = 5 minutes
async def factiontable(interaction: discord.Interaction, factionid: int, days: int, ranking: int, ranktype: app_commands.Choice[str], stat: app_commands.Choice[str]):
    
    #only allow command usage inside the management server
    if interaction.guild.id != management_guild_id:
        await interaction.response.send_message("❌ This command is not available in this server.", ephemeral=True)
        return
    
    
    
    
    
    await interaction.response.defer()

    stats = {
        "xantaken": "Xanax Taken",
        "refills": "Energy Refills",
        "useractivity": "Hours Active",
        "nerverefills": "Nerve Refills",
        "rankedwarhits": "Ranked War Hits",
        "retals": "Retaliations",
        "overdosed": "Overdoses",
        "energydrinkused": "Energy Drinks",
        "alcoholused": "Alcohol Used",
        "victaken": "Vicodin",
        "statenhancersused": "Stat Enhancers"
    }

    today = int(time.time())
    days_selected = today - (days * 24 * 3600)
    chosen_stat = stat.value
    rank_type = ranktype.value

    faction_api_url = f"https://api.torn.com/faction/{factionid}?selections=basic&key={await key_rotator.get_key()}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(faction_api_url) as fac_response:
                if fac_response.status == 200:
                    fac_data = await fac_response.json()
                    fac_name = fac_data["name"]

                    await interaction.followup.send(f"*Generating {rank_type} {ranking} {stats[chosen_stat]} for {fac_name}\n"
                                                    "Results will be sent to your DM*")

                    member_id_name_pairs = [
                        (member_id, fac_data["members"][member_id]["name"]) for member_id in fac_data["members"]
                    ]

                    tasks = [
                        fetch_member_data(session, member_id, chosen_stat, days_selected, key_rotator)
                        for member_id, _ in member_id_name_pairs
                    ]

                    results = await asyncio.gather(*tasks)

                    table_data = []

                    for member_id, diff_value, diff_overdose in results:
                        if diff_value is not None:
                            avg_value = round(diff_value / days, 2)
                            overdose_adj = diff_overdose * 2
                            adjusted_xanax = overdose_adj + diff_value
                            adjusted_avg = round(adjusted_xanax / days, 2)
                            member_name = fac_data["members"][member_id]["name"]
                            table_data.append([f"{member_name} [{member_id}]", diff_value, avg_value, adjusted_xanax, adjusted_avg])

                    if rank_type == "Top":
                        table_data.sort(key=lambda x: x[3] if chosen_stat == "xantaken" else x[2], reverse=True)
                    else:
                        table_data.sort(key=lambda x: x[3] if chosen_stat == "xantaken" else x[2])

                    file_name = await save_to_excel(table_data, fac_name, chosen_stat, days)
                    embed = discord.Embed(title=f"{fac_name} | {rank_type} {ranking} {stats[chosen_stat]} | Last {days} Days", color=discord.Color.blue())

                    for rank, (info, diff, avg, adj_xan, adj_avg) in enumerate(table_data[:ranking], start=1):
                        name, mid = info.split(" [")
                        mid = mid[:-1]
                        embed.add_field(name=f"{rank}: {name} [{mid}]", value=f"{adj_xan} ({adj_avg})", inline=False)

                     # Send a DM to the user
                    user = interaction.user  # The user who invoked the command
                    try:
                        await user.send(embed=embed)
                        await user.send(file=discord.File(file_name))
                        await interaction.followup.send("Results have been sent to your DM.", ephemeral=True)
                    except discord.Forbidden:
                        await interaction.followup.send("I couldn't send you a DM. Please check your privacy settings.", ephemeral=True)

                else:
                    await interaction.channel.send(f"Failed to fetch faction data. HTTP {fac_response.status}", delete_after=30)

    except Exception as e:
        print(f"An error occurred: {e}")
        await interaction.channel.send(f"Error: {str(e)}", delete_after=30)
        
@factiontable.error
async def factiontable_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.CommandOnCooldown):
        # Inform the user about the cooldown
        remaining = round(error.retry_after)
        minutes, seconds = divmod(remaining, 60)
        time_left = f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"
        await interaction.response.send_message(
            f"Please wait **{time_left}** before using this command again.", ephemeral=True
        )
    else:
        # Handle other errors if needed
        await interaction.response.send_message(
            f"An unexpected error occurred: {str(error)}", ephemeral=True)

################################################ [SC10] Compare Faction Member Data ################################################

async def gather_member_data(session, faction_ids, days_selected, today):
    """
    Gather member data from multiple factions over a specified time period.
    
    Args:
        session: aiohttp ClientSession
        faction_ids: List of faction IDs to gather data from
        days_selected: Unix timestamp for the start date
        today: Unix timestamp for the current date
        
    Returns:
        Dictionary containing all member data
    """
    all_member_data = {}
    
    for faction_id in faction_ids:
        faction_api_url = f"https://api.torn.com/faction/{faction_id}?selections=basic&key={await key_rotator.get_key()}"

        async with session.get(faction_api_url) as faction_response:
            if faction_response.status == 200:
                faction_data = await faction_response.json()
                faction_name = faction_data["name"]  # Get the faction name

                for member_id, member_info in faction_data["members"].items():
                    member_name = member_info["name"]

                    # Fetch stats for the selected period and today
                    days_selected_api = (
                        f"https://api.torn.com/user/{member_id}"
                        f"?selections=personalstats"
                        f"&stat=xantaken,refills,rankedwarhits,energydrinkused,statenhancersused,overdosed,useractivity"
                        f"&timestamp={days_selected}"
                        f"&key={await key_rotator.get_key()}"
                    )
                    
                    current_day_api = (
                        f"https://api.torn.com/user/{member_id}"
                        f"?selections=personalstats"
                        f"&stat=xantaken,refills,rankedwarhits,energydrinkused,statenhancersused,overdosed,useractivity"
                        f"&key={await key_rotator.get_key()}"
                    )

                    async with session.get(days_selected_api) as days_selected_response, session.get(current_day_api) as current_day_response:
                        if days_selected_response.status == 200 and current_day_response.status == 200:
                            days_selected_data = await days_selected_response.json()
                            current_day_data = await current_day_response.json()

                            # Calculate differences
                            differences = {
                                stat: current_day_data["personalstats"].get(stat, 0) - days_selected_data["personalstats"].get(stat, 0)
                                for stat in ["xantaken", "refills", "rankedwarhits", "energydrinkused", "statenhancersused", "overdosed", "useractivity"]
                            }

                            all_member_data[member_id] = {
                                "name": member_name,
                                "faction_name": faction_name,
                                "difference": differences
                            }

                            # Add logging here
                            print(f"Finished processing data for {member_name}[{member_id}]")

                        else:
                            print(f"Failed to fetch data for member {member_id}")

                # Log after processing the entire faction
                print(f"Processed data for {faction_id}")         

            else:
                print(f"Failed to fetch faction data for faction {faction_id}")
                
    return all_member_data


async def generate_comparison_report(data, days):
    """
    Generate an XLSX file comparing member stats over a specified period.

    :param data: Aggregated data for all members across factions.
    :param days: Number of days over which stats are compared.
    :return: The filename of the generated report
    """
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Comparison Report"

    # Define headers
    headers = [
        "Faction", "Name", "ID", "Xanax Taken", "Xanax Taken (OD Adjusted)", "Energy Refills",
        "Ranked War Hits", "Energy Drinks Used", "Stat Enhancers Used", "Overdoses", 
        "Hours Active"
    ]
    worksheet.append(headers)

    # Populate data
    for rank, (member_id, stats) in enumerate(data.items(), start=1):
        xanax_taken = stats["difference"]["xantaken"]
        adjusted_xanax = xanax_taken + stats["difference"]["overdosed"] * 2
        hours_active = round(stats["difference"]["useractivity"] / 3600, 2)  # Convert seconds to hours

        row = [
            stats["faction_name"],  # Faction name
            stats["name"],          # Member name
            member_id,              # Member ID
            xanax_taken,            # Unadjusted Xanax Taken
            adjusted_xanax,         # OD-Adjusted Xanax Taken
            stats["difference"]["refills"],
            stats["difference"]["rankedwarhits"],
            stats["difference"]["energydrinkused"],
            stats["difference"]["statenhancersused"],
            stats["difference"]["overdosed"],
            hours_active
        ]
        worksheet.append(row)

    today = datetime.today().strftime('%Y-%m-%d')  # Format the date as YYYY-MM-DD

    # Save file
    file_name = f"{today}_Faction_Comparison_Report_Last_{days}_Days.xlsx"
    workbook.save(file_name)
    return file_name


@client.tree.command(name="compare_member_data", description="Compares member data from multiple factions over a time frame and generates a report.")
@app_commands.describe(faction_ids="Faction IDs separated by a single space.")
@app_commands.checks.cooldown(1, 300)  # Global cooldown for 300 seconds (5 minutes)
async def compare_member_data(interaction: discord.Interaction, *, faction_ids: str, days: int):
    
    #Only allow command usage inside the  management server
    if (interaction.guild.id != management_guild_id):

        await interaction.response.send_message("❌ This command is not available in this server.", ephemeral=True)
        return
    
    await interaction.response.defer()

    today = int(time.time())
    days_selected = today - (days * 24 * 3600)
    faction_ids_list = faction_ids.split()

    try:
        async with aiohttp.ClientSession() as session:
            await interaction.followup.send("Please wait.\n"
                                          "This command is very API call intensive and will take a while to complete.\n"
                                          "Results will be sent to your DM.",
                                          ephemeral=True)
            
            # Use the reusable function to gather data
            all_member_data = await gather_member_data(session, faction_ids_list, days_selected, today)

            # Generate the report
            file_name = await generate_comparison_report(all_member_data, days)

            # Send the report
            user = interaction.user
            try:
                await user.send(content="Here is your comparison report:", file=discord.File(file_name))
                await interaction.followup.send("The report has been sent to your DM.", ephemeral=True)
            except discord.Forbidden:
                await interaction.followup.send("I couldn't send you a DM. Please check your privacy settings.", ephemeral=True)

    except Exception as e:
        print(f"Error in compare_member_data: {e}")
        await interaction.followup.send(f"An error occurred: {e}", ephemeral=True)


################################################ [SC11] Retrieve Faction Spies ################################################

@client.tree.command(name="factionspies", description="Sends spies of a specified faction to discord")
async def factionspies(interaction: discord.Interaction, faction_id: int):
    
    #only allow command usage inside the management server
    if interaction.guild.id not in allowed_guilds:
        await interaction.response.send_message("❌ This command is not available in this server.", ephemeral=True)
        return

    try:

        #Setup the tornstats api key and response
        ts_api_key = "api_key"
        api_url = f"https://www.tornstats.com/api/v2/{ts_api_key}/spy/faction/{faction_id}"
        response = requests.get(api_url)

    
        #start the program if the status code matches
        if response.status_code == 200: 
            #define the json responses
            ts_data = json.loads(response.text)
            #define the main category of the json data as faction
            faction_data = ts_data.get("faction")
            #get the name of the faction
            faction_name = faction_data.get("name")
            #define the nested category of the json data as members
            members = faction_data.get("members")
            

            await interaction.response.send_message(f"*{faction_name} spies are being generated. Please wait before sending another command.*")

            #create empty lists to store data for the excel sheet
            names = []
            ids = []
            bs_def = []
            bs_spd = []
            bs_dex = []
            bs_str = []
            bs_total = []


            #create variables member_data, and iterate through members as items
            for member_id, member_data in members.items():
                
                #define variables for items within members data
                name = member_data.get("name")
                id = member_data.get("id")
                spy = member_data.get("spy")


                #check if there is spy data present for each member
                if spy:

                    #define each stat name, pull it from the spy data and format it as a number
                    defense = "{:,}".format(spy.get("defense"))
                    strength = "{:,}".format(spy.get("strength"))
                    speed = "{:,}".format(spy.get("speed"))
                    dexterity = "{:,}".format(spy.get("dexterity"))
                    total = "{:,}".format(spy.get("total"))

                #if spy is not present for a member, define each stat as N/A
                else:
                    strength = defense = speed = dexterity = total = "N/A"
                
               
                #Append the data to the lists
                names.append(name)
                ids.append(id)
                bs_def.append(defense)
                bs_str.append(strength)
                bs_spd.append(speed)
                bs_dex.append(dexterity)
                bs_total.append(total)


                user_url = f"https://www.torn.com/loader.php?sid=attack&user2ID={id}"

                basic_url = f"https://api.torn.com/user/{id}?selections=basic&key={await key_rotator.get_key}"
                basic_response = requests.get(basic_url)
                
                if basic_response.status_code == 200:
                    basic_data = json.loads(basic_response.text)
                    level = basic_data["level"]

                #setup the embed message
                embed = discord.Embed(
                    colour = discord.Colour.blue(),
                    description = f"**{name} [{id}]** - Level {level}\n\n"
                    f"**Defense:** {defense}\n"
                    f"**Strength:** {strength}\n"
                    f"**Speed:** {speed}\n"
                    f"**Dexterity:** {dexterity}\n"
                    f"**Total:** {total}\n\n"
                    f"[Start Fight]({user_url})"
                    )
                
                #send the embed message
                await interaction.channel.send(embed=embed)
            
            #Create a pandas dataframe with each list
            df = pd.DataFrame({
                "Name": names,
                "ID": ids,
                "Defense": bs_def,
                "Strength": bs_str,
                "Speed": bs_spd,
                "Dexterity": bs_dex,
                "Total": bs_total 
                }) 
               
            #write DataFrame to Excel
            file_path = f"{faction_name}_spies_{current_date}.xlsx"
            df.to_excel(file_path, index=False)
            file = discord.File(file_path)


            #send finalized message at the end of the loop
            await interaction.channel.send("**Spy Report Finalized**\n", file=file) 
            

        else:
            print(f"Failed to fetch data. Status code: {response.status_code}")

        
    except Exception as e:
        print(f"An error has occured: {e}")

################################################ [SC12] Export Tornstats Faction Spies ################################################

@client.tree.command(name="exportspies", description="Exports Tornstats spies of a specified faction as an attachment to Discord")
async def exportspies(interaction: discord.Interaction, faction_id: int):
    
    if (
        interaction.guild
        and interaction.guild.id == elemental_family_guild_id
        and interaction.channel.id not in allowed_channel_ids
        ):

        await interaction.response.send_message("❌ This command is not available in this channel\n"
                                                "Please use the dedicated bot command channel", ephemeral=True)
        return


    try:

        #Setup the tornstats api key and response
        ts_api_key = "api_key"
        api_url = f"https://www.tornstats.com/api/v2/{ts_api_key}/spy/faction/{faction_id}"
        response = requests.get(api_url)

        #start the program if the status code matches
        if response.status_code == 200: 
            #define the json response as data
            data = json.loads(response.text)
            #define the main category of the json data as faction
            faction_data = data.get("faction")
            #get the name of the faction
            faction_name = faction_data.get("name")
            #define the nested category of the json data as members
            members = faction_data.get("members")
            

            #create empty lists to store data for the excel sheet
            names = []
            ids = []
            bs_def = []
            bs_spd = []
            bs_dex = []
            bs_str = []
            bs_total = []


            #create variables member_data, and iterate through members as items
            for member_id, member_data in members.items():
                #define variables for items within members data
                name = member_data.get("name")
                id = member_data.get("id")
                spy = member_data.get("spy")
                
                #check if there is spy data present for each member
                if spy:

                    #define each stat name, pull it from the spy data and format it as a number
                    defense = "{:,}".format(spy.get("defense"))
                    strength = "{:,}".format(spy.get("strength"))
                    speed = "{:,}".format(spy.get("speed"))
                    dexterity = "{:,}".format(spy.get("dexterity"))
                    total = "{:,}".format(spy.get("total"))

                #if spy is not present for a member, define each stat as N/A
                else:
                    strength = defense = speed = dexterity = total = "N/A"
                
               
                #Append the data to the lists
                names.append(name)
                ids.append(id)
                bs_def.append(defense)
                bs_str.append(strength)
                bs_spd.append(speed)
                bs_dex.append(dexterity)
                bs_total.append(total)

            
            #Create a pandas dataframe with each list
            df = pd.DataFrame({
                "Name": names,
                "ID": ids,
                "Defense": bs_def,
                "Strength": bs_str,
                "Speed": bs_spd,
                "Dexterity": bs_dex,
                "Total": bs_total 
                }) 
               
            #write DataFrame to Excel
            file_path = f"{faction_name}_spies_{current_date}.xlsx"
            df.to_excel(file_path, index=False)
            file = discord.File(file_path)

            #send finalized message at the end of the loop
            await interaction.response.send_message(f"*The spy report on {faction_name} has been exported.*\n", file=file) 
            
        else:
            print(f"Failed to fetch data. Status code: {response.status_code}")

    except Exception as e:
        print(f"An error has occured: {e}")

################################################ [SC13] Start Armory Alerts ################################################
@client.tree.command(name="startarmoryalerts", description="Starts the alerts for checking inventory status of the armory")

#set up the command to only be run by the bot ownwer
@commands.is_owner()

#create the command to send with discord interaction slash commands
async def startarmoryalerts(interaction: discord.Interaction):

    #check if the user has a role id that matches the test roles
    if interaction.user.id != BOT_USER_ID:
        await interaction.response.send_message("❌ You do not have permission to use this command.", ephemeral=True)
        return
    
    
    if not scheduledcheck.is_running():
        scheduledcheck.start()
        await interaction.response.send_message("Armory alerts started!", ephemeral=True)
    else:
        await interaction.response.send_message("Armory alerts are already running!", ephemeral=True)

################################################ [SC14] Stop Armory Alerts ################################################
@client.tree.command(name="stoparmoryalerts", description="Stops the armory alerts")
@commands.is_owner()
async def stoptarmoryalerts(interaction: discord.Interaction):

    #check if the user has a role id that matches the test roles
    if interaction.user.id != BOT_USER_ID:
        await interaction.response.send_message("❌ You do not have permission to use this command.", ephemeral=True)
        return
    

    if scheduledcheck.is_running():
        scheduledcheck.stop()
        await interaction.response.send_message("Armory alerts have been stopped!", ephemeral=True)
    else:
        await interaction.response.send_message("Armory alerts are not running.", ephemeral=True)

#loop the task to check twice per day
@tasks.loop(hours=12)
async def scheduledcheck():
    


    fac1_api_key = "api_key"
    #fac2_api_key = ""
    #fac3_api_key = ""

    #setup pings for alerts
    ping_channel_id = "channel_id" #setup to the channel ID
    guild_id = "guild_id" #guild ID
    role_name = "FAC1" #setup the role to ping

    #setup pings for testing purposes
    '''ping_channel_id = ping_channel_i #setup to the channel ID
    guild_id = guild_id 
    role_name = "test" #setup the test role to ping'''


    ping_channel = client.get_channel(ping_channel_id)
    guild = client.get_guild(guild_id)  # Get the guild of the interaction
    ping_role = discord.utils.get(guild.roles, name=role_name)


    if ping_role is None:
        await ping_channel.send("Role not found!")
        return

    try:
        
        #setup faction armory api urls
        booster_api = f"https://api.torn.com/faction/8706?selections=boosters&key={await fac1_key_rotator.get_key()}"
        temp_api = f"https://api.torn.com/faction/8706?selections=temporary&key={await fac1_key_rotator.get_key()}"
        med_api = f"https://api.torn.com/faction/8706?selections=medical&key={await fac1_key_rotator.get_key()}"
        drugs_api = f"https://api.torn.com/faction/8706?selections=drugs&key={await fac1_key_rotator.get_key()}"

        #create aiohttp connection for async
        async with aiohttp.ClientSession() as session:
            
            async with session.get(booster_api) as booster_response, \
                       session.get(temp_api) as temp_response, \
                       session.get(med_api) as med_response, \
                       session.get(drugs_api) as drugs_response:

                #verify all the selections match status code 200
                if booster_response.status != 200 or temp_response.status != 200 or med_response.status != 200 or drugs_response.status != 200:
                    await ping_channel.send("An error has occurred while fetching data from the API.")
                    return

                #setup the api data as json responses
                booster_report = await booster_response.json()
                temp_report = await temp_response.json()
                med_report = await med_response.json()
                drugs_report = await drugs_response.json()

                

                #initialize the variables as 0
                beer_total = 0
                lbc_total = 0
                smoke_total = 0
                tear_gas_total = 0
                empty_bb_total = 0
                xanax_total = 0
                smfak_total = 0
                fak_total = 0

                #initialize the variables for the minimum values required in the armory
                beer_min = 1000
                lbc_min = 20
                smoke_min = 200
                tear_gas_min = 200
                empty_bb_min = 200
                xanax_min = 1000
                smfak_min = 200
                fak_min = 200
                

                #Verify the structure of booster_report, and get the quantity of beer and lbc
                if 'boosters' in booster_report:
                    for booster in booster_report['boosters']:
                        if booster["name"] == "Bottle of Beer":
                            beer_total = booster["quantity"]
                        if booster["name"] == "Lawyer's Business Card":
                            lbc_total = booster["quantity"]

                #Verify the structure of temp_report, and get the quantity of smoke and tear gas grenades
                if 'temporary' in temp_report:
                    for temp in temp_report['temporary']:
                        
                        if temp["name"] == "Smoke Grenade":
                            smoke_total = temp["quantity"]
                            smoke_avail = temp["available"]
                            
                        if temp["name"] == "Tear Gas":
                            tear_gas_total = temp["quantity"]
                            tear_gas_avail = temp["available"]

                        if temp["name"] == "Epinephrine":
                           epi_total = temp["quantity"]
                           epi_avail = temp["available"]

                        if temp["name"] == "Melatonin":
                            mela_total = temp["quantity"]
                            mela_avail = temp["available"]

                        if temp["name"] == "Serotonin":
                            sero_total = temp["quantity"]
                            sero_avail = temp["available"]

                        if temp["name"] == "Tyrosine":
                            tyro_total = temp["quantity"]
                            tyro_avail = temp["available"]

                #Verify the structure of med_report, and get the quantity of empty bloodbags
                if 'medical' in med_report:
                    for med in med_report['medical']:
                        
                        if med["name"] == "Empty Blood Bag":
                            empty_bb_total = med["quantity"]

                        if med["name"] == "Small First Aid Kit":
                            smfak_total = med["quantity"]

                        if med["name"] == "First Aid Kit":
                            fak_total = med["quantity"]


                #Verify the structure of drugs_report, and get the quantity of xanax
                if 'drugs' in drugs_report:
                    for drug in drugs_report['drugs']:
                        if drug["name"] == "Xanax":
                            xanax_total = drug["quantity"]


                #set xanax to alert if less than 1000
                if xanax_total < xanax_min:
                   
                   #calculate xanax to add to the armory
                    xanax_to_add = xanax_min - xanax_total
                    
                    #create the alert message
                    xan_message = (
                        f"**ARMORY ALERT**\n"
                        f"There is only {xanax_total} Xanax in the Armory.\n"
                        f"Please add at least {xanax_to_add} more to the Armory."
                    )

                    #send the xanax message to the defined channel and ping the role
                    await ping_channel.send(f"{ping_role.mention} {xan_message}")
                
                #set lawyer business cards to alert if less than 10
                if lbc_total < lbc_min:
                    
                    #get the amount to add to the armory
                    lbc_to_add = lbc_min - lbc_total
                    
                    #create the alert message
                    lbc_message = (
                        f"**ARMORY ALERT**\n"
                        f"There are only {lbc_total} Lawyer Business Cards in the Armory.\n"
                        f"Please add at least {lbc_to_add} more to the Armory."
                    )

                    #send the lbc message in the defined channel and ping the role
                    await ping_channel.send(f"{lbc_message}")

                #set beer to alert if less than 1000
                if beer_total < beer_min:
                    
                    #get the amount to add to the armory
                    beer_to_add = beer_min - beer_total
                    
                    #create the alert message
                    beer_message = (
                        f"**ARMORY ALERT**\n"
                        f"There are only {beer_total} Bottles of Beer in the Armory.\n"
                        f"Please add at least {beer_to_add} more to the Armory."
                    )

                    #send the beer message in the defined channel and ping the role  
                    await ping_channel.send(f"{beer_message}")

                #set smoke grenades available to alert if less than 200
                if smoke_avail < smoke_min:
                    
                    #calculate the amount to add to the armory
                    smoke_to_add = smoke_min - smoke_avail

                    #create the alert message
                    smoke_message = (
                        f"**ARMORY ALERT**\n"
                        f"There are only {smoke_avail} avaialble Smoke Grenades in the Armory.\n"
                        f"Please add at least {smoke_to_add} more to the Armory."
                    )

                    #send the smoke message in the defined channel and ping the role
                    await ping_channel.send(f"{smoke_message}")

                #set tear gas to alert if less than 200
                if tear_gas_avail < tear_gas_min:
                    
                    #calculate the amount to add to the armory
                    tear_gas_to_add = tear_gas_min - tear_gas_avail
                    
                    #create the alert message
                    tear_gas_message = (
                        f"**ARMORY ALERT**\n"
                        f"There are only {tear_gas_avail} available Tear Gas Grenades in the Armory.\n"
                        f"Please add at least {tear_gas_to_add} more to the Armory."
                    )

                    #send the tear gas message in the defined channel and ping the role
                    await ping_channel.send(f"{tear_gas_message}")

                #set empty blood bags to alert if less than 100
                if empty_bb_total < empty_bb_min:
                    
                    #calculate the amount needed to add to the armory
                    empty_bb_to_add = empty_bb_min - empty_bb_total
                    
                    #create the alert message
                    empty_bb_message = (
                        f"**ARMORY ALERT**\n"
                        f"There are only {empty_bb_total} Empty Blood Bags in the Armory.\n"
                        f"Please add at least {empty_bb_to_add} more to the Armory."
                    )

                    #send the empty bb message in the defined channel and ping the role
                    await ping_channel.send(f"{empty_bb_message}")
                    


                #set small first aid kits to alert if less than 100
                if smfak_total < smfak_min:
                    
                    #calculate the amount needed to add to the armory
                    smfak_to_add = smfak_min - smfak_total
                    
                    #create the alert message
                    smfak_message = (
                        f"**ARMORY ALERT**\n"
                        f"There are only {smfak_total} Small First Aid Kits in the Armory.\n"
                        f"Please add at least {smfak_to_add} more to the Armory."
                    )

                    #send the empty bb message in the defined channel and ping the role
                    await ping_channel.send(f"{smfak_message}")


                #set first aid kits to alert if less than 100
                if fak_total < fak_min:
                    
                    #calculate the amount needed to add to the armory
                    fak_to_add = fak_min - fak_total
                    
                    #create the alert message
                    fak_message = (
                        f"**ARMORY ALERT**\n"
                        f"There are only {fak_total} First Aid Kits in the Armory.\n"
                        f"Please add at least {fak_to_add} more to the Armory."
                    )

                    #send the empty bb message in the defined channel and ping the role
                    await ping_channel.send(f"{fak_message}")



                    '''#Respond to the interaction in Discord
                    await ping_channel.send(
                        f"Lawyer Business Cards: {lbc_total}\n"
                        f"Beer: {beer_total}\n"
                        f"Smoke Grenades: {smoke_total}\n"
                        f"Tear Gas Grenades: {tear_gas_total}\n"
                        f"Empty Bloodbags: {empty_bb_total}\n"
                        f"Xanax: {xanax_total}"
                    )'''

                 

    except Exception as e:
        print(f"An error has occurred: {e}")
        await ping_channel.send(f"An error has occurred: {e}")

################################################ [SC15] Armory Consumables Summary ################################################
@client.tree.command(name="consumablesummary", description="Sends a summary of the consumables in the Carbon Armory")
async def consumablesummary(interaction: discord.Interaction):

    #only allow command usage inside the management server
    if interaction.guild.id != management_guild_id:
        await interaction.response.send_message("❌ This command is not available in this server.", ephemeral=True)
        return
    

    await interaction.response.defer()
    fac1_api_key = "api_key"
    #fac2_api_key = ""
    #fac3_api_key = ""
    
    try:
        #setup faction armory api urls
        booster_api = f"https://api.torn.com/faction/8706?selections=boosters&key={await fac1_key_rotator.get_key()}"
        temp_api = f"https://api.torn.com/faction/8706?selections=temporary&key={await fac1_key_rotator.get_key()}"
        med_api = f"https://api.torn.com/faction/8706?selections=medical&key={await fac1_key_rotator.get_key()}"
        drugs_api = f"https://api.torn.com/faction/8706?selections=drugs&key={await fac1_key_rotator.get_key()}"

        #create aiohttp connection for async
        async with aiohttp.ClientSession() as session:
            
            async with session.get(booster_api) as booster_response, \
                       session.get(temp_api) as temp_response, \
                       session.get(med_api) as med_response, \
                       session.get(drugs_api) as drugs_response:

                #verify all the selections match status code 200
                if booster_response.status != 200 or temp_response.status != 200 or med_response.status != 200 or drugs_response.status != 200:
                    await interaction.channel.send("An error has occurred while fetching data from the API.")
                    return

                #setup the api data as json responses
                booster_report = await booster_response.json()
                temp_report = await temp_response.json()
                med_report = await med_response.json()
                drugs_report = await drugs_response.json()

                #initialize the variables as 0
                beer_total = 0
                lbc_total = 0
                smoke_total = 0
                tear_gas_total = 0
                epi_total = 0
                mela_total = 0
                sero_total = 0
                tyro_total = 0
                empty_bb_total = 0
                xanax_total = 0
                smfak_total = 0
                fak_total = 0

                #Verify the structure of booster_report, and get the quantity of beer and lbc
                if 'boosters' in booster_report:
                    for booster in booster_report['boosters']:
                        if booster["name"] == "Bottle of Beer":
                            beer_total = booster["quantity"]
                        if booster["name"] == "Lawyer's Business Card":
                            lbc_total = booster["quantity"]

                #Verify the structure of temp_report, and get the quantity of smoke and tear gas grenades
                if 'temporary' in temp_report:
                    for temp in temp_report['temporary']:
                        
                        if temp["name"] == "Smoke Grenade":
                            smoke_total = temp["quantity"]
                            smoke_avail = temp["available"]
                            
                        if temp["name"] == "Tear Gas":
                            tear_gas_total = temp["quantity"]
                            tear_gas_avail = temp["available"]

                        if temp["name"] == "Epinephrine":
                           epi_total = temp["quantity"]
                           epi_avail = temp["available"]

                        if temp["name"] == "Melatonin":
                            mela_total = temp["quantity"]
                            mela_avail = temp["available"]

                        if temp["name"] == "Serotonin":
                            sero_total = temp["quantity"]
                            sero_avail = temp["available"]

                        if temp["name"] == "Tyrosine":
                            tyro_total = temp["quantity"]
                            tyro_avail = temp["available"]



                #Verify the structure of med_report, and get the quantity of empty bloodbags
                if 'medical' in med_report:
                    for med in med_report['medical']:
                        
                        if med["name"] == "Empty Blood Bag":
                            empty_bb_total = med["quantity"]

                        if med["name"] == "Small First Aid Kit":
                            smfak_total = med["quantity"]

                        if med["name"] == "First Aid Kit":
                            fak_total = med["quantity"]

                #Verify the structure of drugs_report, and get the quantity of xanax
                if 'drugs' in drugs_report:
                    for drug in drugs_report['drugs']:
                        if drug["name"] == "Xanax":
                            xanax_total = drug["quantity"]


                #Respond to the interaction in Discord
                embed = discord.Embed(
                    colour = discord.Colour.blue(),
                    description =
                        
                        f"**Xanax**\n"
                        f"Total: {xanax_total}\n"

                        f"**Lawyer Business Cards**\n"
                        f"Total: {lbc_total}\n"

                        f"**Bottles of Beer**\n"
                        f"Total: {beer_total}\n"

                        f"**Empty Blood Bags**\n"
                        f"Total: {empty_bb_total}\n"

                        f"**Small First Aid Kits**\n"
                        f"Total: {smfak_total}\n"

                        f"**First Aid Kits**\n"
                        f"Total: {fak_total}\n"
                        
                        f"**Smoke Grenades**\n" 
                        f"Total: {smoke_total}\n"
                        f"Available: {smoke_avail}\n"

                        f"**Tear Gas Grenades**\n"
                        f"Total: {tear_gas_total}\n"
                        f"Available: {tear_gas_avail}\n"

                        f"**Epinephrine**\n"
                        f"Total: {epi_total}\n"
                        f"Available: {epi_avail}\n"

                        f"**Melatonin**\n"
                        f"Total: {mela_total}\n"
                        f"Available: {mela_avail}\n"

                        f"**Serotonin**\n"
                        f"Total: {sero_total}\n"
                        f"Available: {sero_avail}\n"

                        f"**Tyrosine**\n"
                        f"Total: {tyro_total}\n"
                        f"Available: {tyro_avail}\n",

                    title = "Armory Consumables Summary"
                    )

                await interaction.followup.send(embed=embed)


    except Exception as e:
        print(f"An error has occurred: {e}")

################################################ [SC16] Compare Faction Battle Stats ################################################

@client.tree.command(name="compare_fac_stats", description="Compares Faction Spies of Two Factions")
@app_commands.describe(stat_range="Choose Low, Mid or High Stat Range to Display")
@app_commands.choices(stat_range=[
    app_commands.Choice(name="Low", value="Low"),
    app_commands.Choice(name="Mid", value="Mid"),
    app_commands.Choice(name="High", value="High")
])

async def compare_fac_stats(interaction: discord.Interaction, faction1_id: int, faction2_id: int, stat_range: discord.app_commands.Choice[str]):
    
    if (
        interaction.guild
        and interaction.guild.id == family_guild_id
        and interaction.channel.id not in allowed_channel_ids
        ):

        await interaction.response.send_message("❌ This command is not available in this channel\n"
                                                "Please use the dedicated bot command channel", ephemeral=True)
        return
    
    

    try:
        # Setup the tornstats api key and URLs
        ts_api_key = "api_key"
        fac1_url = f"https://www.tornstats.com/api/v2/{ts_api_key}/spy/faction/{faction1_id}"
        fac2_url = f"https://www.tornstats.com/api/v2/{ts_api_key}/spy/faction/{faction2_id}"


        await interaction.response.send_message("Please wait while the data processes", ephemeral=True)
        
        # Setup async with aiohttp sessions
        async with aiohttp.ClientSession() as session:
            # Sync the fac1 api pull and response
            async with session.get(fac1_url) as fac1_response:
                # Sync the fac2 api pull and response
                async with session.get(fac2_url) as fac2_response:
                    # Verify the status codes are 200 before proceeding
                    if fac1_response.status == 200 and fac2_response.status == 200:
                        
                    
                        # Save the responses jsons
                        fac1_json = await fac1_response.json()
                        fac2_json = await fac2_response.json()

                        # Grab the data from the faction category
                        fac1_data = fac1_json.get("faction")
                        fac2_data = fac2_json.get("faction")

                        # Grab the data of the faction name
                        fac1_name = fac1_data.get("name")
                        fac2_name = fac2_data.get("name")

                        # Grab the data from the members category
                        fac1_members = fac1_data.get("members")
                        fac2_members = fac2_data.get("members")

                        # Create dictionaries to store the total stat counts
                        fac1_count = {"over_100b": 0, "50b_to_100b": 0, "20b_to_50b": 0, 
                                    "10b_to_20b": 0, "5b_to_10b": 0, "1b_to_5b": 0, 
                                    "under_1b": 0, "over_10b": 0, "7.5b_to_10b": 0, 
                                    "5b_to_7.5b": 0, "3b_to_5b": 0, "2b_to_3b": 0, 
                                    "1b_to_2b": 0, "500m_to_1b": 0, "under_500m": 0, 
                                    "over_5b": 0, "4b_to_5b": 0, "3b_to_4b": 0, 
                                    "2b_to_3b": 0, "1b_to_2b": 0, "500m_to_1b": 0, 
                                    "250m_to_500m": 0, "under_250m": 0}

                        fac2_count = {"over_100b": 0, "50b_to_100b": 0, "20b_to_50b": 0, 
                                    "10b_to_20b": 0, "5b_to_10b": 0, "1b_to_5b": 0, 
                                    "under_1b": 0, "over_10b": 0, "7.5b_to_10b": 0, 
                                    "5b_to_7.5b": 0, "3b_to_5b": 0, "2b_to_3b": 0, 
                                    "1b_to_2b": 0, "500m_to_1b": 0, "under_500m": 0, 
                                    "over_5b": 0, "4b_to_5b": 0, "3b_to_4b": 0, 
                                    "2b_to_3b": 0, "1b_to_2b": 0, "500m_to_1b": 0, 
                                    "250m_to_500m": 0, "under_250m": 0}

                        def categorize_member_stats(member_stats, bs_count):
                            total_stats = int(member_stats.replace(",", ""))
                            
                            if stat_range.value == "High":
                                if total_stats >= 100_000_000_000:
                                    bs_count["over_100b"] += 1
                                elif total_stats >= 50_000_000_000:
                                    bs_count["50b_to_100b"] += 1
                                elif total_stats >= 20_000_000_000:
                                    bs_count["20b_to_50b"] += 1
                                elif total_stats >= 10_000_000_000:
                                    bs_count["10b_to_20b"] += 1
                                elif total_stats >= 5_000_000_000:
                                    bs_count["5b_to_10b"] += 1
                                elif total_stats >= 1_000_000_000:
                                    bs_count["1b_to_5b"] += 1
                                else:
                                    bs_count["under_1b"] += 1
                            
                            elif stat_range.value == "Mid":
                                if total_stats >= 10_000_000_000:
                                    bs_count["over_10b"] += 1
                                elif total_stats >= 7_500_000_000:
                                    bs_count["7.5b_to_10b"] += 1
                                elif total_stats >= 5_000_000_000:
                                    bs_count["5b_to_7.5b"] += 1
                                elif total_stats >= 3_000_000_000:
                                    bs_count["3b_to_5b"] += 1
                                elif total_stats >= 2_000_000_000:
                                    bs_count["2b_to_3b"] += 1
                                elif total_stats >= 1_000_000_000:
                                    bs_count["1b_to_2b"] += 1
                                elif total_stats >= 500_000_000:
                                    bs_count["500m_to_1b"] += 1
                                else:
                                    bs_count["under_500m"] += 1
                            
                            else:  # Low range
                                if total_stats >= 5_000_000_000:
                                    bs_count["over_5b"] += 1
                                elif total_stats >= 4_000_000_000:
                                    bs_count["4b_to_5b"] += 1
                                elif total_stats >= 3_000_000_000:
                                    bs_count["3b_to_4b"] += 1
                                elif total_stats >= 2_000_000_000:
                                    bs_count["2b_to_3b"] += 1
                                elif total_stats >= 1_000_000_000:
                                    bs_count["1b_to_2b"] += 1
                                elif total_stats >= 500_000_000:
                                    bs_count["500m_to_1b"] += 1
                                elif total_stats >= 250_000_000:
                                    bs_count["250m_to_500m"] += 1
                                else:
                                    bs_count["under_250m"] += 1

                        # Process the iteration for faction 1 members
                        for member_id, member_data in fac1_members.items():
                            spy = member_data.get("spy")
                            if spy:
                                total_bs = "{:,}".format(spy.get("total"))
                                categorize_member_stats(total_bs, fac1_count)

                        # Process the iteration for faction 2 members
                        for member_id, member_data in fac2_members.items():
                            spy = member_data.get("spy")
                            if spy:
                                total_bs = "{:,}".format(spy.get("total"))
                                categorize_member_stats(total_bs, fac2_count)

                        # Define x based on the selected range
                        if stat_range.value == "High":
                            
                            x = ["<1B", 
                                 "1-5B", 
                                 "5-10B", 
                                 "10-20B", 
                                 "20-50B", 
                                 "50-100B", 
                                 "100B+"]
                            
                            y1 = [fac1_count["under_1b"], 
                                  fac1_count["1b_to_5b"], 
                                  fac1_count["5b_to_10b"], 
                                  fac1_count["10b_to_20b"], 
                                  fac1_count["20b_to_50b"], 
                                  fac1_count["50b_to_100b"], 
                                  fac1_count["over_100b"]]
                            
                            y2 = [fac2_count["under_1b"], 
                                  fac2_count["1b_to_5b"], 
                                  fac2_count["5b_to_10b"], 
                                  fac2_count["10b_to_20b"], 
                                  fac2_count["20b_to_50b"], 
                                  fac2_count["50b_to_100b"], 
                                  fac2_count["over_100b"]]
                            
                            title = "(High Range)"
                        
                        # if stat range selected is "mid"
                        elif stat_range.value == "Mid":
                            
                            x = ["<500M", 
                                 "500M\n to\n 1B", 
                                 "1-2B", "2-3B", 
                                 "3-5B", "5-7.5B", 
                                 "7.5-10B", "10B+"]
                            
                            y1 = [fac1_count["under_500m"], 
                                  fac1_count["500m_to_1b"], 
                                  fac1_count["1b_to_2b"], 
                                  fac1_count["2b_to_3b"], 
                                  fac1_count["3b_to_5b"], 
                                  fac1_count["5b_to_7.5b"], 
                                  fac1_count["7.5b_to_10b"], 
                                  fac1_count["over_10b"]]
                           
                            y2 = [fac2_count["under_500m"], 
                                  fac2_count["500m_to_1b"], 
                                  fac2_count["1b_to_2b"], 
                                  fac2_count["2b_to_3b"], 
                                  fac2_count["3b_to_5b"], 
                                  fac2_count["5b_to_7.5b"], 
                                  fac2_count["7.5b_to_10b"], 
                                  fac2_count["over_10b"]]
                            
                            title = "(Mid Range)"
                        
                        #if stat range selected is "Low"
                        else:  
                            
                            x = ["<250M", 
                                 "250\n to\n 500M", 
                                 "500M\n to\n 1B", 
                                 "1-2B", 
                                 "2-3B", 
                                 "3-4B", 
                                 "4-5B", 
                                 "5B+"]
                            
                            y1 = [fac1_count["under_250m"], 
                                  fac1_count["250m_to_500m"], 
                                  fac1_count["500m_to_1b"], 
                                  fac1_count["1b_to_2b"], 
                                  fac1_count["2b_to_3b"], 
                                  fac1_count["3b_to_4b"], 
                                  fac1_count["4b_to_5b"], 
                                  fac1_count["over_5b"]]
                            
                            y2 = [fac2_count["under_250m"], 
                                  fac2_count["250m_to_500m"], 
                                  fac2_count["500m_to_1b"], 
                                  fac2_count["1b_to_2b"], 
                                  fac2_count["2b_to_3b"], 
                                  fac2_count["3b_to_4b"], 
                                  fac2_count["4b_to_5b"], 
                                  fac2_count["over_5b"]]
                            
                            title = "(Low Range)"



                        # start building the bar chart
                        bar_width = 0.35
                        index = range(len(x)) 

                        # Setting background color to dimgray
                        plt.figure(facecolor="dimgray")
                        plt.gca().set_facecolor('dimgray')
                        
                        bars1 = plt.bar(index, y1, bar_width, label=f"{fac1_name}", color="indianred")
                        bars2 = plt.bar([i + bar_width for i in index], y2, bar_width, label=f"{fac2_name}", color="teal")
                        
                        plt.xlabel("Battle Stats")
                        plt.ylabel("Members")
                        plt.title(f"Comparison of Faction Stats {title}")
                        plt.xticks([i + bar_width / 2 for i in index], x)
                        plt.yticks(range(0, max(max(y1), max(y2)) + 5, 5)) 
                        plt.legend(loc="upper right")
                        
                        # Adding data labels on the bars
                        for bars, data in zip([bars1, bars2], [y1, y2]):
                            for bar, val in zip(bars, data):
                                if val != 0:  # Check if value is not 0
                                    plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() / 2, round(val, 2),
                                            ha='center', va='center', color='darkgray', fontsize=10)
                       
                        plt.tight_layout()
                        chart_buffer = BytesIO()
                        plt.savefig(chart_buffer, format="png")
                        chart_buffer.seek(0)
                        plt.close()
                
                        await interaction.channel.send(file=discord.File(chart_buffer, filename=f'{fac1_name}_vs_{fac2_name}_chart.png'))
                    
                    else:
                        await interaction.followup.send("Failed to retrieve data for one or both factions.", ephemeral=True)

    except Exception as e:
        print(f"An error has occurred: {e}")
        await interaction.followup.send("An error occurred while processing the request.", ephemeral=True)

################################################ [SC17] Admin Panel ###################################

class CloseTicketView(discord.ui.View):
    
    """View that appears inside each ticket channel, allowing users to close or delete it."""
    def __init__(self,timeout=None):
        super().__init__(timeout=timeout)

    @discord.ui.button(label="bot", style=discord.ButtonStyle.primary, emoji="🤖")
    async def ping_bot(self, interaction: discord.Interaction, button: discord.ui.Button):
        bot_user = interaction.guild.get_member(BOT_USER_ID)
        if bot_user:
            await interaction.channel.send(f"<@{BOT_USER_ID}>, you have been requested in this ticket!")
            await interaction.response.send_message("✅ Bot Developer pinged!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Bot Developer not found in this server!", ephemeral=True)

    @discord.ui.button(label="Bot2", style=discord.ButtonStyle.primary, emoji="🤖")
    async def ping_bot2(self, interaction: discord.Interaction, button: discord.ui.Button):
        bot2_user = interaction.guild.get_member(BOT2_USER_ID)
        if bot2_user:
            await interaction.channel.send(f"{bot2_user.mention}, you have been requested in this ticket!")
            await interaction.response.send_message("✅ Bot2 Developer pinged!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Bot2 developer not found in this server!", ephemeral=True)

    @discord.ui.button(label="Close Ticket", style=discord.ButtonStyle.danger, emoji="🔒")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Archives the ticket by renaming it within the Technology category instead of deleting it."""
        
        guild = interaction.guild
        current_channel = interaction.channel

        # Determine new ticket name based on type
        if "bug-report" in current_channel.name:
            new_name = "resolved-bug-report"
        elif "suggestion" in current_channel.name:
            new_name = "archived-suggestion"
        elif "help" in current_channel.name:
            new_name = "resolved-help"
        else:
            new_name = "archived-ticket"

        # Ensure the channel stays in the Technology category
        technology_category = discord.utils.get(guild.categories, name="Technology")
        if not technology_category:
            await interaction.response.send_message(
                "❌ The 'Technology' category does not exist. Please create it first.", ephemeral=True
            )
            return

        # Rename the channel while keeping it in the Technology category
        await current_channel.edit(name=new_name, category=technology_category)
        await interaction.response.send_message(f"✅ Ticket has been archived as `{new_name}`.", ephemeral=True)

    @discord.ui.button(label="Delete Ticket", style=discord.ButtonStyle.danger, emoji="🗑️")
    async def delete_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Deletes the ticket channel permanently."""
        await interaction.response.send_message("🛑 This ticket will be **deleted** in a few seconds...", ephemeral=True)
        await interaction.channel.delete()

class AdminPanelView(discord.ui.View):
    """View for the main ticket selection panel (in the main channel)."""
    def __init__(self, timeout=None):
        super().__init__(timeout=timeout)

    @discord.ui.button(label="Create a Bug Report", style=discord.ButtonStyle.danger, emoji="🐞")
    async def bug_report_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Creates a bug-report ticket."""
        await self.create_ticket(interaction, "bug-report")

    @discord.ui.button(label="Make a Suggestion", style=discord.ButtonStyle.success, emoji="💡")
    async def suggestion_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Creates a suggestion ticket."""
        await self.create_ticket(interaction, "suggestion")

    @discord.ui.button(label="Ask for Help", style=discord.ButtonStyle.primary, emoji="📩")
    async def help_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Creates a help ticket with the Help Guide Panel."""
        await self.create_ticket(interaction, "help")

    async def create_ticket(self, interaction: discord.Interaction, ticket_type: str):
        """Creates a new ticket channel for bug reports, suggestions, or help tickets."""

        guild = interaction.guild
        category = discord.utils.get(guild.categories, name="Technology")

        if not category:
            await interaction.response.send_message("❌ No category named 'Technology' exists.", ephemeral=True)
            return

        # 🔹 Create a new ticket channel
        new_channel = await guild.create_text_channel(name=f"{ticket_type}", category=category)

        # 🔹 Descriptions for each ticket type
        descriptions = {
            "bug-report": (
                "**Bug Report Ticket** 🐞\n"
                "Click a button below to interact with this ticket.\n\n"
                "🔹 Provide details about the bug (commands used, expected behavior, etc.).\n"
                "🔹 Press 'Close Ticket' once the issue is resolved.\n"
                "🔹 Press 'Delete Ticket' to permanently delete the ticket."
            ),
            "suggestion": (
                "**Suggestion Ticket** 💡\n"
                "Click a button below to interact with this ticket.\n\n"
                "🔹 Describe your suggestion and how it improves the bot.\n"
                "🔹 Press 'Close Ticket' once your suggestion is reviewed.\n"
                "🔹 Press 'Delete Ticket' to permanently delete the ticket."
            ),
            "help": (
                "**Help Ticket** 📩\n"
                "Click a button below to interact with this ticket.\n\n"
                "🔹 Ask your questions about using the bot.\n"
                "🔹 Select the bot you need help with.\n"
                "🔹 Press 'Close Ticket' once you no longer need assistance.\n"
                "🔹 Press 'Delete Ticket' to permanently delete the ticket."
            )
        }

        # 🔹 Default to generic description if ticket type is unknown
        description = descriptions.get(ticket_type, "Click a button below to interact with this ticket.")

        # 🔹 Create and send the embed
        embed = discord.Embed(title=f"{ticket_type.capitalize()} Ticket", description=description, color=discord.Color.blue())
        await new_channel.send(embed=embed, view=CloseTicketView())


@client.tree.command(name="create_admin_panel", description="Sends an embed with buttons to open a ticket")
async def create_admin_panel(interaction: discord.Interaction):

    #check if the user has a role id that matches the test roles
    if interaction.user.id != BOT_USER_ID:
        await interaction.response.send_message("❌ You do not have permission to use this command.", ephemeral=True)
        return
    
  
    await interaction.response.send_message("Refreshing admin panel...", ephemeral=True) #Respond to interaction
    await interaction.channel.purge()  # Clear all messages previously in the channel
    await interaction.channel.send(embed=FAQGuideView().embeds[0], view=FAQGuideView()) #Send FAQ Panel using followup.send() after deferring
    await interaction.channel.send(embed=HelpTicketGuideView().embeds[0], view=HelpTicketGuideView()) #Send the Command Guide

    # Create the embed for the Admin Panel
    embed = discord.Embed(
        title="Ticket Panel",
        description=(
            "Click a button below to create a ticket\n\n"
            "🔹 Create a Bug Report for bugs and issues with one of the bots\n"
            "🔹 Make a suggestion for improvements\n"
            "🔹 Ask for help with the bot"
        ),
        color=discord.Color.green()
    )

    await interaction.channel.send(embed=embed, view=AdminPanelView())  #Send the Admin Panel
    await interaction.delete_original_response() #Delete interaction response

######################################## [SC18] Export Single Spy #####################################
async def fetch_spy_stats(user_id: int):
    try:
        ts_api_key = "api_key"
        api_url = f"https://www.tornstats.com/api/v2/{ts_api_key}/spy/user/{user_id}"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(api_url) as response:
                if response.status != 200:
                    return default_stats()

                data = await response.json()
                spy_data = data.get("spy", {})

                if not spy_data:
                    return default_stats()

                # Extract raw stats
                strength = spy_data.get("strength")
                defense = spy_data.get("defense")
                speed = spy_data.get("speed")
                dexterity = spy_data.get("dexterity")

                # Format each stat individually
                formatted_strength = f"{strength:,}" if isinstance(strength, int) else "N/A"
                formatted_defense = f"{defense:,}" if isinstance(defense, int) else "N/A"
                formatted_speed = f"{speed:,}" if isinstance(speed, int) else "N/A"
                formatted_dexterity = f"{dexterity:,}" if isinstance(dexterity, int) else "N/A"

                # Calculate total only if all stats are present
                total = "N/A"
                if all(isinstance(stat, int) for stat in [strength, defense, speed, dexterity]):
                    total = f"{(strength + defense + speed + dexterity):,}"

                # Format timestamp
                timestamp = int(spy_data.get("timestamp", 0))
                spy_report_date = datetime.fromtimestamp(timestamp, timezone.utc).strftime('%Y-%m-%d')

                return {
                    "strength": formatted_strength,
                    "defense": formatted_defense,
                    "speed": formatted_speed,
                    "dexterity": formatted_dexterity,
                    "total": total,
                    "spy_report_date": spy_report_date
                }
    
    except Exception as e:
        print(f"Error fetching spy data: {e}")
        return default_stats()

def format_spy_stats_for_dibs(spy_stats: dict) -> str:
    """Format spy stats as a single summed and abbreviated value or N/A."""
    try:
        # Convert all stats to integers
        str_val = int(spy_stats['strength'].replace(',', '')) if spy_stats['strength'] != 'N/A' else 0
        def_val = int(spy_stats['defense'].replace(',', '')) if spy_stats['defense'] != 'N/A' else 0
        spd_val = int(spy_stats['speed'].replace(',', '')) if spy_stats['speed'] != 'N/A' else 0
        dex_val = int(spy_stats['dexterity'].replace(',', '')) if spy_stats['dexterity'] != 'N/A' else 0

        # If all stats are 0 (were N/A), return N/A
        if all(val == 0 for val in [str_val, def_val, spd_val, dex_val]):
            return 'N/A'

        # Sum all stats
        total = str_val + def_val + spd_val + dex_val

        # Abbreviate the total
        if total >= 1_000_000_000:
            return f"{total/1_000_000_000:.1f}b"
        elif total >= 1_000_000:
            return f"{total/1_000_000:.1f}m"
        elif total >= 1_000:
            return f"{total/1_000:.1f}k"
        return str(total)
    except Exception as e:
        print(f"Error formatting spy stats: {e}")
        return 'N/A'

def default_stats():
    return {
        "strength": "N/A",
        "defense": "N/A",
        "speed": "N/A",
        "dexterity": "N/A",
        "total": "N/A",
        "spy_report_date": "N/A"
    }

@client.tree.command(name="export_single_spy", description="Exports Tornstats spy of a single user")
async def exportspies(interaction: discord.Interaction, user_id: int):
    
    if (
        interaction.guild
        and interaction.guild.id == elemental_family_guild_id
        and interaction.channel.id not in allowed_channel_ids
        ):

        await interaction.response.send_message("❌ This command is not available in this channel\n"
                                                "Please use the dedicated bot command channel", ephemeral=True)
        return
    
    
    
    await interaction.response.defer()

    stats = await fetch_spy_stats(user_id)

    name = await user_fetcher.get_user_name(user_id)
    
    embed = discord.Embed(title=f"{name} [{user_id}]", color=discord.Color.blue())
    embed.add_field(
        name="**Spy Report\n\n**",
        value=(
            f"**Strength:** {stats['strength']}\n"
            f"**Defense:** {stats['defense']}\n"
            f"**Speed:** {stats['speed']}\n"
            f"**Dexterity:** {stats['dexterity']}\n"
            f"**Total:** {stats['total']}"
        ),
        inline=False
    ).set_footer(text=f"Spy last updated: {stats['spy_report_date']}")
    
    await interaction.followup.send(embed=embed)

######################################### [SC19] Add API Key  ########################################
@client.tree.command(name="add_api_key", description="Privately add your API key to improve bot capabilities")
async def add_api_key(interaction: discord.Interaction, api_key: str):


    #only allow command usage inside the management server
    '''if interaction.guild.id != management_guild_id:
        await interaction.response.send_message("❌ This command is not available in this server.", ephemeral=True)
        return'''

    await interaction.response.defer(ephemeral=True)

    #load the environment variable
    load_dotenv(override=True)

####################################### Define variables #######################################
   
    #save the api key from the command as new_api_key
    new_api_key = api_key

    #grab the last 4 characters of the api key
    last_4_digits = new_api_key[-4:]

    #create a protected view for the users api key
    protected_api_key = f"xxxxxxxx{last_4_digits}"
    
    #retrieve the list of keys by splitting them by the comma and ensuring they are existing
    api_keys = os.getenv("api_keys", "").split(",")
    fac3_api_keys = os.getenv("fac3_api_keys", "").split(",")
    fac2_api_keys = os.getenv("fac2_api_keys", "").split(",")
    fac1_api_keys = os.getenv("fac1_api_keys", "").split(",")

    #map the faction name to their API Key list
    key_dict = { 
        "fac1": fac1_api_keys,
        "fac2": fac2_api_keys,
        "fac3": fac3_api_keys,
        "General": api_keys

    }

    faction_ids = {
        "fac1": "fac1_id",
        "fac2": "fac2_id",
        "fac3": "fac3_id"
    }

    #if api key is already in the api keys list, send error message and stop execution
    if any(new_api_key in keys for keys in key_dict.values()):
        await interaction.followup.send(f"**KEY ADDITION FAILED**\n\n"
                                        f"API KEY: {protected_api_key}\n"
                                        f"Your key is already in use", 
                                        ephemeral=True)
        return
    
   
####################################### Check and Append api_keys list #######################################
    
    test_pass = False #initialize test pass as false

    #first check the lowest access level
    public_test_url = f"https://api.torn.com/v2/user?selections=basic&key={new_api_key}"
    pub_key_response = requests.get(public_test_url)
    pub_key_json = pub_key_response.json()
    error_data = pub_key_json.get("error")

    #check the users faction information
    fac_basic_url = f"https://api.torn.com/faction/?selections=basic&key={new_api_key}"
    fac_basic_response = requests.get(fac_basic_url)
    fac_basic_json = fac_basic_response.json()
  

    #check the lowest access level first, and save response data if the status code is 200
    if pub_key_response.status_code == 200:
        name = pub_key_json.get("name")
        id = pub_key_json.get("id")
     
    
        if fac_basic_response.status_code == 200:
            test_pass = True
            print(test_pass)
            fac_name = fac_basic_json.get("name")
            fac_id = fac_basic_json.get("id")
            print(f"Error Info: ", fac_basic_response.status_code)

            
    #if the request failed, send error message
    else:
        
        await interaction.followup.send(f"KEY ADDITION FAILED\n\n"
                                        f"API KEY: {protected_api_key}\n"
                                        f"CODE: {pub_key_response.status_code}",
                                        ephemeral=True)
        return

    
    #next, test if the key level is limited
    general_limited_test_url = f"https://api.torn.com/v2/user/attacks?limit=1&key={new_api_key}"
    gen_key_response = requests.get(general_limited_test_url)
    gen_key_json = gen_key_response.json()



    #if the key level passed the public key test but failed the limited test - set the key as public and append as general key
    if gen_key_response.status_code != 200 or gen_key_json.get("error", {}).get("code") == 16:
        key_level = "Public" #set the key as public key
        print(f"Key Level:", key_level)
        add_api_key(f"api_keys", new_api_key) #append the key to the general api key list

    
    else:
         
        #next, check if the key has faction access
        faction_limited_test_url = f"https://api.torn.com/faction/{fac_id}?selections=attacksfull&key={new_api_key}"
        fac_key_response = requests.get(faction_limited_test_url)
        fac_key_json = fac_key_response.json()

        #if the key level passed the limited personal data check but failed faction access - set the key as limited and append as general key
        if fac_key_response.status_code != 200 or fac_key_json.get("error", {}).get("code") == 16:
            key_level = "Limited" #set the key as limited key
            print(f"Key Level:", key_level)
            add_api_key(f"api_keys", new_api_key) #append the key to api_keys in key_dict

        
        #all tests passed, and we can save the faction key as the faction name and append the dictionary
        else: 
            key_level = fac_name.lower()
            print(f"Key Level:", key_level)
            add_api_key(f"{key_level}_api_keys", new_api_key) #append the key to api_keys in key_dict

        print(f"Error Info:", gen_key_response.status_code)



    #if it exists, get the code and message
    if error_data:

        error_code = error_data.get("code")
        error_message = error_data.get("error")
        

        #handle the various error codes with proper response

        if error_code == 7: #user not in the correct faction
            await interaction.followup.send(
                f"**KEY ADDITION FAILED**\n\n"
                f"**API KEY:** {protected_api_key}\n"
                f"**MESSAGE:** Wrong Faction",
                ephemeral=True
            )
            return
        
        elif error_code == 10: #user in federal jail
            await interaction.followup.send(
                f"**KEY ADDITION FAILED**\n\n"
                f"**API KEY:** {protected_api_key}\n"
                f"**MESSAGE:** You cannot add keys from Federal Jail!",
                ephemeral=True
            )
            return
        
        elif error_code == 12: #could not read key from Torn DB
            await interaction.followup.send(
                f"**KEY ADDITION FAILED**\n\n"
                f"**API KEY:** {protected_api_key}\n"
                f"**MESSAGE:** Failed to read key from Torn’s Database",
                ephemeral=True
            )
            return
        
        elif error_code == 16: #access level too low
            await interaction.followup.send(
                f"**KEY ADDITION FAILED**\n\n"
                f"**API KEY:** {protected_api_key}\n"
                f"**MESSAGE:** Access level for this key is lower than you added, please make a the selection that matches the access level of your key",
                ephemeral=True
            )
            return
        
        elif error_code == 17: #torn backend error
            await interaction.followup.send(
                f"**KEY ADDITION FAILED**\n\n"
                f"**API KEY:** {protected_api_key}\n"
                f"**MESSAGE:** Torn backend error, please try again",
                ephemeral=True
            )
            return
        
        elif error_code == 18: #paused key
            await interaction.followup.send(
                f"**KEY ADDITION FAILED**\n\n"
                f"**API KEY:** {protected_api_key}\n"
                f"**MESSAGE:** Your key is paused, please check your key settings and try again",
                ephemeral=True
            )
            return  


    #set the icon based on the users faction, if public key use guild icon
    if fac_name == "fac1":
        icon = fac1_icon
    elif fac_name == "fac2":
        icon = fac2_icon
    elif fac_name == "fac3":
        icon = fac3_icon
    else:
        icon = guild_icon
   
    #create embed for public key
    if key_level == "Public":
        embed = discord.Embed(
            title=f"{name}\n"
                f"Thank you for adding a Public Access API Key to the Bot.",
                            
            description=f"Your key will be used in the following areas:\n\n"
                        f"* Faction Data Tracking\n"
                        f"* Leaderboards\n"
                        f"* Player Data\n"
                        f"* Faction War Advantages\n"
        ).set_footer(text="Successfully added API Key",
                            icon_url = icon)
    
    #create embed for limited key
    elif key_level == "Limited":
        embed = discord.Embed(
            title=f"{name}\n"
                f"Thank you for adding a Limited Access API Key to the Bot",
                            
            description=f"Your key will be used in the following areas:\n\n"
                        f"* Faction Data Tracking\n"
                        f"* Leaderboards\n"
                        f"* Player Data\n"
                        f"* Faction War Advantages\n"
        ).set_footer(text="Successfully added API Key",
                            icon_url = icon)
    
    #create embed for faction access key
    else:
        embed = discord.Embed(
            title=f"{name}\n"
            f"Thank you for adding a Faction Access API Key to the Bot.",
                            description=f"Your key will be used in the following areas:\n\n"
                                        f"* Faction Data Tracking\n"
                                        f"* Leaderboards\n"
                                        f"* Player Data\n"
                                        f"* Faction War Advantages\n"
                                        f"* Faction War Payout and Data Sheets\n"
                                        f"* OC2 Planning and Payout Sheets\n"
                                        f"* Recruitment Modules\n"
                                        f"* Competition Results\n"
                        ).set_footer(text="Successfully added API Key",
                                          icon_url = icon)




    #send embed
    await interaction.followup.send(embed=embed,
                                    ephemeral=True)

####################################### Class to add API Key to .env ################################

def add_api_key(env_var: str, new_key: str, env_file=".env"):


    load_dotenv()

    #read current environment variables
    env_data = {}
    if os.path.exists(env_file):
        with open(env_file, "r") as file:
            for line in file:
                key, _, value = line.strip().partition("=")
                env_data[key] = value

    #update target variable
    existing_keys = env_data.get(env_var, "").split(",")
    if new_key not in existing_keys:
        existing_keys.append(new_key)
        env_data[env_var] = ",".join(filter(None, existing_keys))

    #write environment variables
    with open(env_file, "w") as file:
        for key, value in env_data.items():
            file.write(f"{key}={value}\n")

################################# [SC20] Enable War Newsletter Pings #################################
#set to store processed message IDs
processed_messages = set()

@client.tree.command(name="enable_war_pings", description="Pings the selected faction in the war channel when a push newsie is sent during war")
@app_commands.describe(faction="Choose which faction you belong to")
@app_commands.choices(faction=[
    app_commands.Choice(name="fac1", value="fac1"),
    app_commands.Choice(name="fac2", value="fac2"),
    app_commands.Choice(name="fac3", value="fac3"),
    app_commands.Choice(name="Test", value="Test")

])

async def enable_war_pings(interaction: discord.Interaction, faction: discord.app_commands.Choice[str]): 
    

    #check if the user has a role id that matches the test roles
    if interaction.user.id != BOT_USER_ID:
        await interaction.response.send_message("❌ You do not have permission to use this command.", ephemeral=True)
        return
    

    await interaction.response.defer(ephemeral=True) #defer the command interaction to avoid timeouts


    war_ping_loop.start_time = time.time()  #store the current timestamp when command is issued


    #check if the loop is already running, if not start it
    if not war_ping_loop.is_running():
        war_ping_loop.start(faction)

    await interaction.followup.send("✅ War pings enabled!") #send confirmation response

@tasks.loop(seconds=10)
async def war_ping_loop(faction: discord.app_commands.Choice[str]):

    try:

        #set faction IDs
        fac1_id = "fac1_id"
        fac2_id = "fac2_id"
        fac3_id = "fac3_id"

       
        trigger_words = {"push", "pushing", "turtle", "stop", "bonus"} #save trigger words
        typo_threshold = 0.75 #set typo threshold to 75%


        #create class to check for typos in the trigger words
        def check_for_similar_words(word, keywords, threshold): 
            matches = get_close_matches(word, keywords, n=1, cutoff=threshold) #save the matches 
            return bool(matches)

        #if the faction selection was fac1, make the api call to get the user inbox data
        if faction.value == "fac1":

            #save the the api url for the messages data, using the fac1 key rotator
            message_url = f"https://api.torn.com/v2/user?selections=messages&key={await fac1_key_rotator.get_key()}"
            
            #save the api url for the member list using fac1 id, and the fac1 key rotator
            faction_members_url = f"https://api.torn.com/v2/faction/{fac1_id}/members?striptags=true&key={await fac1_key_rotator.get_key()}"
           
            #save the role id to ping for fac1, using a test role for now
            ping_role_id = fac1_ping_role_id

            channel = client.get_channel(fac1_war_channel)


        elif faction.value == "fac2":
            message_url = f"https://api.torn.com/v2/user?selections=messages&key={await fac2_key_rotator.get_key()}"
            faction_members_url = f"https://api.torn.com/v2/faction/{fac2_id}/members?striptags=true&key={await fac2_key_rotator.get_key()}"
            ping_role_id = fac2_ping_role_id
            channel = client.get_channel(xe_war_channel)


        elif faction.value == "fac3":
            message_url = f"https://api.torn.com/v2/user?selections=messages&key={await fac3_key_rotator.get_key()}"
            faction_members_url = f"https://api.torn.com/v2/faction/{fac3_id}/members?striptags=true&key={await fac3_key_rotator.get_key()}"
            ping_role_id = fac3_ping_role_id
            channel = client.get_channel(li_war_channel)


        elif faction.value == "Test":
            message_url = f"https://api.torn.com/v2/user?selections=messages&key={await fac1_key_rotator.get_key()}"
            faction_members_url = f"https://api.torn.com/v2/faction/{fac1_id}/members?striptags=true&key={await fac1_key_rotator.get_key()}"
            ping_role_id = fac1_test_ping_role
            channel = client.get_channel(test_channel)

            

        #get faction member information and save it to json
        members_response = requests.get(faction_members_url)
        members_data = members_response.json()

        #make member data work with both list and dict formats
        if isinstance(members_data, dict):
            members = members_data.get("members", {})
            if isinstance(members, dict):
                member_info_dict = {member_id: member_info.get("name", "Unknown") 
                                  for member_id, member_info in members.items()}
            else:
                member_info_dict = {str(i): member.get("name", "Unknown") 
                                  for i, member in enumerate(members)}
        else:
            member_info_dict = {str(i): member.get("name", "Unknown") 
                              for i, member in enumerate(members_data)}

        
        message_response = requests.get(message_url) #make the api call using requests, and save the response
        message_data = message_response.json() #save the data from the response in JSON format


        #check if error present in response data, print the data with the error
        if "error" in message_data:
            print(f"Message API Error: {message_data['error']}")
            return
  
        #ensure there are messages
        if "messages" not in message_data:
            print("No 'messages' in message data")
            return
            
        #save the messages found in the api response
        messages = message_data["messages"]
        #if no messages print no messages found
        if not messages:
            print("No messages found")
            return

        #get latest message and its ID
        latest_message_id, latest_message = max(messages.items(), key=lambda x: x[1]["timestamp"])
        message_type = latest_message.get("type", "") #get the type key from the json and save it as the message type

        #ensure the type of message is a faction newsletter, otherwise skip it
        if message_type != "Faction newsletter":
            print(f"Skipping message ID {latest_message_id}: Not a faction newsletter (Type: {message_type})")
            return
        

        #print response data for debugging
        print("Raw latest message data:")
        print(latest_message)
        print(f"Message ID: {latest_message_id}")
        
      
        current_msg_time = float(latest_message["timestamp"]) #save the latest message the user recieved
        start_time = getattr(war_ping_loop, 'start_time', 0) #save the start time of the loop to compare against the latest message timestamp
        

        #print message timestamp information for debugging
        print(f"Raw message timestamp: {latest_message['timestamp']}")
        print(f"Converted message timestamp: {current_msg_time}")
        print(f"Start time: {start_time}")
        
        #check if the message is before the timestamp, with a small buffer
        if current_msg_time <= start_time:
            print("Message is older than command initiation")
            return

        #check if latest message recieved has already been processed, to avoid duplicate sending of newsletters
        if latest_message_id in processed_messages:
            print(f"Already processed message ID: {latest_message_id}")
            return
            

        sender_name = latest_message["name"] #save the sender name of the message
        message_content = latest_message["title"] #save the information from the title


        #ensure that replies are not being considered to avoid the bot pinging for every reply to the original message
        if message_content.lower().startswith("re:"):
            print("Skipping reply message")
            return
        
        #clean the message title by setting it as a single string and filtering through each character and converting it to lowercase
        cleaned_message = ''.join(char.lower() for char in message_content
                                  #keep all alpha numeric characters and spaces 
                                  if char.isalnum() or char.isspace())
        
       
        words = cleaned_message.split() #save the words from the title by splitting the single cleaned message string by whitepase
        has_trigger = False #set trigger words to false by default


        #iterate through each word from the message title
        for word in words:
            
            #check if any of the words match the trigger words within the 75% typo threshold
            if word in trigger_words or check_for_similar_words(word, trigger_words, typo_threshold):
                has_trigger = True #if trigger word was found, set trigger to True
                print(f"Trigger word or similar found: {word}")
                break


        #create the embed for the discord message
        embed = discord.Embed(
            title="Update",
            url="https://www.torn.com/factions.php?step=your&type=1#/",
            description=f"{sender_name} sent a [faction newsletter](https://www.torn.com/messages.php#/p=inbox/) with the following title:\n**{message_content}**",
            color=discord.Color.blue()
        )



        if not has_trigger:
            print(f"No trigger words or similar matches found in message: {message_content}")
            
            if sender_name in member_info_dict.values():
                print(f"Sender {sender_name} is in faction but no trigger words detected. Sending discord message without ping.")
                processed_messages.add(latest_message_id)  # Mark it as processed even if not pinging
                war_ping_loop.start_time = current_msg_time  # Update start time
                await channel.send(embed=embed)
            return
        
        
        
        #print the sender name to debug incase of spoof messages
        print(f"Sender name: {sender_name}")

        #ensure sender name matched a user in your faction, to avoid being triggered maliciously 
        if sender_name not in member_info_dict.values():
            print(f"Sender {sender_name} not in faction members") #print if a sender name if they weren't in your faction
            return


        processed_messages.add(latest_message_id) #save the message id to processed messages to avoid duplicate sending
        war_ping_loop.start_time = current_msg_time #set the current start time to last processed message timestamp

        print(f"Updated start_time to: {war_ping_loop.start_time}") #print for debug

        
        #channel = client.get_channel(channel_id) #bot dev test channel
        #channel = client.get_channel(channel_id) #war channel
    

        #check if the channel id matches
        if channel:
            
            ping_role = channel.guild.get_role(int(ping_role_id)) #convert the ping role to an int
            
            #if ping role is found
            if ping_role:
                print(f"Role ID: {ping_role.id}")
                print(f"Role mention format: {ping_role.mention}")
                print(f"Role mentionable: {ping_role.mentionable}")
                print(f"Bot permissions: {channel.guild.me.guild_permissions}")
                
                await channel.send(f"{ping_role.mention} {message_content}") #ping the role id in the channel, with the message title
                await channel.send(embed=embed) #send the embed with the update the urls
            
            else:
                print(f"Could not find role with ID: {ping_role_id}") #else no role matched print for debug
                await channel.send(f"fac1 {message_content}") 
                await channel.send(embed=embed) #send the embed with the update the urls


    #catch the exceptions and print errors for debug
    except Exception as e:
        print(f"Error in war_ping_loop: {str(e)}")
        print(f"Full error: {traceback.format_exc()}")


####################################### Disable War Pings #######################################################
@client.tree.command(name="disable_war_pings", description="Stops the newsletter mirroring.")
async def disable_war_pings(interaction: discord.Interaction): 
    
  
    #check if the user has a role id that matches the test roles
    if interaction.user.id != BOT_USER_ID:
        await interaction.response.send_message("❌ You do not have permission to use this command.", ephemeral=True)
        return

    # Check if the loop is running
    if war_ping_loop.is_running():
        war_ping_loop.cancel()  # Stop the task
        await interaction.response.send_message("✅ War pings have been disabled.", ephemeral=True)
    else:
        await interaction.response.send_message("⚠️ War pings are not currently running.", ephemeral=True)

##################################### [SC21] Dibs Panel #####################################
dibs_message = None  # Store the dibs message to update later

##################################### Dibs Button Classes #####################################
class DibsButton(discord.ui.Button):
    def __init__(self, member_name: str, user_id: str):
        super().__init__(label=f"Claim Dibs on {member_name}!", style=discord.ButtonStyle.primary)
        self.member_name = member_name
        self.user_id = user_id
        self.claimed = False
    
    async def reset_button(self, interaction: discord.Interaction):
        await asyncio.sleep(60)  # Wait for 1 minute
        if self.claimed:
            self.disabled = False
            self.label = f"Claim Dibs on {self.member_name}!"
            self.claimed = False
            try:
                await interaction.message.edit(view=self.view)
            except discord.errors.NotFound:
                pass

    async def callback(self, interaction: discord.Interaction):
        self.disabled = True
        self.label = f"Dibs on {self.member_name} claimed by {interaction.user.name}"
        self.claimed = True
        await interaction.response.edit_message(view=self.view)
        
        # Send ephemeral message with attack link
        attack_url = f"https://www.torn.com/loader2.php?sid=getInAttack&user2ID={self.user_id}"
        await interaction.followup.send(
            f"You have claimed dibs on {self.member_name}!\n"
            f"Attack Link: {attack_url}\n"
            "⚠️ You have 1 minute after they leave the hospital to make your attack.",
            ephemeral=True
        )
        
        asyncio.create_task(self.reset_button(interaction))

class DibsView(discord.ui.View):
    def __init__(self, members: dict):
        super().__init__(timeout=None)  # No timeout since we want the view to persist
        # Create a button for each available member
        for member_data in members.values():
            self.add_item(DibsButton(member_data['name'], str(member_data['userid'])))

##################################### Enemy Faction Handler #####################################
class EnemyFactionHandler:
    def __init__(self, enemy_faction_id: int, key_rotator):
        self.enemy_faction_id = enemy_faction_id
        self.key_rotator = key_rotator
        self.base_url = "https://api.torn.com/v2/faction"
        self.faction_name = None  # Initialize as None

    async def initialize(self):
        """Get faction name once during initialization."""
        if self.faction_name is None:  # Only get the name if we don't have it
            api_key = await self.key_rotator.get_key()
            faction_url = f"{self.base_url}/{self.enemy_faction_id}/basic?key={api_key}"

            async with aiohttp.ClientSession() as session:
                async with session.get(faction_url) as response:
                    if response.status != 200:
                        self.faction_name = "Unknown Faction"
                        return
                    
                    data = await response.json()
                    self.faction_name = data.get("basic", {}).get("name", "Unknown Faction")

    async def get_enemy_members(self):
        """Fetches enemy faction members and filters those in hospital for ≤ 5 minutes."""
        api_key = await self.key_rotator.get_key()
        faction_members_url = f"{self.base_url}/{self.enemy_faction_id}/members?striptags=true&key={api_key}"

        async with aiohttp.ClientSession() as session:
            async with session.get(faction_members_url) as response:
                if response.status != 200:
                    print(f"Members API request failed with status {response.status}")
                    return {}
                
                data = await response.json()
                members = data.get("members", [])
                filtered_members = {}
                
                for member in members:
                    if member.get("status", {}).get("state") == "Hospital":
                        description = member.get("status", {}).get("description", "")
                        hospital_time = self.extract_hospital_time(description)
                        

                        #configure hospital timer for which members to show in the embed
                        if hospital_time <= 10:

                            #filter the members with their information
                            filtered_members[str(member.get("id"))] = {
                                "name": member.get("name"),
                                "userid": member.get("id"),
                                "hospital_time": hospital_time,
                                "until": member.get("status", {}).get("until")
                            }

                return filtered_members

    def extract_hospital_time(self, description: str) -> int:
        """Extracts hospital time in minutes from the description."""
        if not description:
            return 99999

        # Extract the first number that appears before "mins" or "minutes"
        match = re.search(r'(\d+)\s*(?:mins?|minutes?)', description)
        # Ignore any numbers that come after "hrs" or "hours"
        if match and not re.search(r'hrs|hours', description[:match.start()]):
            return int(match.group(1))
            
        return 99999

    def get_faction_name(self):
        """Returns the stored faction name."""
        return self.faction_name if self.faction_name else "Unknown Faction"

##################################### Refresh Function #####################################
async def refresh_dibs_bot(channel: discord.TextChannel, faction_name: str, enemy_faction_id: int, key_rotator):
    global dibs_message
    enemy_handler = EnemyFactionHandler(enemy_faction_id, key_rotator)
    
    # Initialize once to get faction name
    await enemy_handler.initialize()

    while True:
        members = await enemy_handler.get_enemy_members()
        
        # Add spy stats for each member
        for member_data in members.values():
            spy_stats = await fetch_spy_stats(member_data['userid'])
            member_data['spy_stats'] = spy_stats

        # Sort members by hospital time
        sorted_members = sorted(
            members.values(),
            key=lambda x: x['hospital_time'],
            reverse=True
        )

        available_members = [
            f"🏥 {data['name']} ({format_spy_stats_for_dibs(data['spy_stats'])}) - {data['hospital_time']} min left"
            for data in sorted_members
        ]

        member_list = "\n\n".join(available_members) if available_members else "❌ No members in hospital for ≤ 10 minutes."

        embed = discord.Embed(
            title=enemy_handler.get_faction_name(),  # Use the stored faction name
            description=f"Available Users for Dibs:\n\n{member_list}",
            color=discord.Color.green()
        )

        view = DibsView(dict(zip([str(m['userid']) for m in sorted_members], sorted_members)))

        if dibs_message:
            await dibs_message.edit(embed=embed, view=view)
        else:
            dibs_message = await channel.send(embed=embed, view=view)

        await asyncio.sleep(30)

        
##################################### Dibs Bot Command #####################################
@client.tree.command(name="enable_dibs_bot", description="Creates a panel to claim dibs on war hits")
@app_commands.describe(
    faction="Choose which faction you belong to",
    enemy_faction_id="ID of the enemy faction to track"
)
@app_commands.choices(faction=[
    app_commands.Choice(name="fac1", value="fac1"),
    app_commands.Choice(name="fac2", value="fac2"),
    app_commands.Choice(name="fac3", value="fac3")
])
async def enable_dibs_bot(
    interaction: discord.Interaction, 
    faction: app_commands.Choice[str],
    enemy_faction_id: int
):
    
    #check if the user has a role id that matches the test roles
    if interaction.user.id != BOT_USER_ID:
        await interaction.response.send_message("❌ You do not have permission to use this command.", ephemeral=True)
        return

    await interaction.response.send_message("Refreshing Dibs Bot...", ephemeral=True)
    await interaction.channel.purge()  # Clear all messages in the channel

    # Initial embed while fetching data
    embed = discord.Embed(
        title=f"Dibs Panel",
        description="Fetching enemy faction members...",
        color=discord.Color.green()
    ).set_footer(text="Enemy list refreshes every 30 seconds")

    global dibs_message
    dibs_message = await interaction.channel.send(embed=embed, view=DibsView({}))

    # Start background task to refresh dibs bot every 30 seconds
    asyncio.create_task(refresh_dibs_bot(interaction.channel, faction.value, enemy_faction_id, key_rotator))

    await interaction.followup.send("✅ Dibs Bot is now active and will refresh every 30 seconds.", ephemeral=True)


################################################ Recruitment Forum Mirroring ################################################

#Config
max_tracked_authors = 10
default_check_interval = 2  #minutes
thread_id = 15909136  # The recruitment thread ID
comparison_days = 30  # Fixed number of days for player info comparison

#storage
tracked_authors = deque(maxlen=max_tracked_authors)  # Store last 10 author IDs
tracking_status = {
    "enabled": False,
    "last_check_time": None,
    "last_post_time": None,  # Track the timestamp of the last processed post
    "interval_minutes": default_check_interval,
    "target_channels": {}  # guild_id -> channel_id mapping
}

@tasks.loop(minutes=default_check_interval)
async def check_recruitment_thread():
    """Background task that checks for new posts in the recruitment thread"""
    
    if not tracking_status["enabled"] or not tracking_status["target_channels"]:
        return
    
    try:
        # Update last check time
        tracking_status["last_check_time"] = int(time.time())
        
        # Fetch thread data from API
        thread_url = f"https://api.torn.com/v2/forum/{thread_id}/thread?key={await key_rotator.get_key()}"
        response = requests.get(thread_url)

        print(response)
        
        if response.status_code != 200:
            print(f"Error fetching thread data: {response.status_code}")
            return
        
        thread_data = json.loads(response.text)
        
        # Extract the latest poster info
        if "thread" in thread_data and "last_poster" in thread_data["thread"]:
            
            author = thread_data["thread"]["last_poster"]
            author_id = author["id"]
            author_name = author["username"]
            last_post_time = thread_data["thread"]["last_post_time"]

            #create url for to the inbox
            msg_url = f"https://www.torn.com/messages.php#/p=compose&XID={author_id}"
            dm_url = f"https://www.torn.com/profiles.php?XID={author_id}"

            print(f"User: {author_name} [{author_id}]"
                  f"Last Post Time: {last_post_time}")
            
            # Skip if we've seen this post before or this author is already tracked
            if tracking_status["last_post_time"] == last_post_time:
                print(f"No new posts since last check.")
                return
                
            if author_id in tracked_authors:
                print(f"Author {author_name} [{author_id}] already processed recently. Updating last post time only.")
                tracking_status["last_post_time"] = last_post_time
                return
            
            # Update tracking info
            tracked_authors.append(author_id)
            tracking_status["last_post_time"] = last_post_time
            
            print(f"New post detected! Author: {author_name} [{author_id}], Time: {last_post_time}")
            
            # Create a message for each configured channel
            for guild_id, channel_id in tracking_status["target_channels"].items():
                try:
                    guild = client.get_guild(int(guild_id))
                    if not guild:
                        print(f"Guild {guild_id} not found")
                        continue
                        
                    channel = guild.get_channel(int(channel_id))
                    if not channel:
                        print(f"Channel {channel_id} not found in guild {guild_id}")
                        continue
                    
                    print(f"Sending post to channel {channel.name} in {guild.name}")
                    
                    # Create a fake interaction for the player info function - with message filtering
                    class FakeInteraction:
                        def __init__(self, guild, channel, block_init_messages=False):
                            self.guild = guild
                            self.channel = channel
                            self.response = self
                            self.followup = channel
                            self.block_init_messages = block_init_messages
                        
                        async def defer(self, ephemeral=False, thinking=False):
                            # Silent defer, don't show any messages
                            pass
                            
                        async def edit_original_response(self, content=None):
                            pass
                            
                        async def send(self, content=None, embed=None, **kwargs):
                            # Block any initialization messages
                            if self.block_init_messages and content and (
                                "initializing" in content.lower() or
                                "retrieving" in content.lower() or
                                "loading" in content.lower() or
                                "please wait" in content.lower() or
                                "processing" in content.lower() or
                                "calculating" in content.lower() or
                                "fetching" in content.lower() or
                                "generating" in content.lower()
                            ):
                                return None  # Don't send initialization messages
                            
                            # Send other messages normally
                            return await self.channel.send(content=content, embed=embed, **kwargs)
                    
                    # Create silent interaction that blocks all initialization messages
                    silent_interaction = FakeInteraction(guild, channel, block_init_messages=True)
                    
                    # Post intro message first
                    fac_forum_url = "https://www.torn.com/forums.php#/p=threads&f=24&t=15909136"
                    intro_message = await channel.send(
                        f"📢 **[New Post in Faction Recruitment Forum]({fac_forum_url})**\n"
                        f"**[{author_name}]({dm_url})** [{author_id}] is looking for a new faction"
                    )
                    
                    # Get the default 30-day player info embed using the silent interaction
                    default_embed = await get_player_info(silent_interaction, author_id, comparison_days)
                    
                    if default_embed:
                        # Create a view with all the buttons - explicitly set timeout to None
                        decision_view = View(timeout=None)
                        
                        # Recruit button (grey)
                        recruit_button = Button(label="Recruit", style=discord.ButtonStyle.gray)
                        
                        # fac3-Decline button (green)
                        fac3_decline_button = Button(label="fac3-Decline", style=discord.ButtonStyle.success)
                        
                        # fac2-Decline button (blue)
                        fac2_decline_button = Button(label="fac2-Decline", style=discord.ButtonStyle.primary)
                        
                        # fac1-Decline button (red)
                        fac1_decline_button = Button(label="fac3-Decline", style=discord.ButtonStyle.danger)
                        
                        # Reference to store the embed message
                        embed_message = None
                        
                        # Track which decline buttons have been pressed
                        decline_status = {
                            "fac3": False,
                            "fac3": False,
                            "fac1": False
                        }
                        
                        # Define available timeframes
                        timeframes = ['30', '60', '90', '180', '365']
                        
                        # Store embeds for different timeframes
                        player_embeds = {
                            '30': default_embed,
                            '60': None,
                            '90': None,
                            '180': None,
                            '365': None
                        }
                        
                        # Track current timeframe index
                        current_timeframe_index = 0
                        
                        # Function to update embed header based on timeframe
                        def get_embed_header(timeframe):
                            return f"**{timeframe}-Day Report for [{author_name}]({dm_url})** [{author_id}]:"
                        
                        # Function to update the embed display
                        async def update_embed_display(interaction=None):
                            timeframe = timeframes[current_timeframe_index]
                            
                            # Update button labels for navigation based on current position
                            prev_index = (current_timeframe_index - 1) % len(timeframes)
                            next_index = (current_timeframe_index + 1) % len(timeframes)
                            
                            prev_button.label = f"←{timeframes[prev_index]}d"
                            next_button.label = f"{timeframes[next_index]}d→"
                            
                            # Get the embed for this timeframe if we don't already have it
                            if not player_embeds[timeframe]:
                                if interaction:
                                    # Just defer without a thinking message
                                    await interaction.response.defer(ephemeral=True)
                                
                                # Use the silent interaction to get player info without any progress messages
                                player_embeds[timeframe] = await get_player_info(silent_interaction, author_id, int(timeframe))
                            
                            if player_embeds[timeframe]:
                                # Update the existing embed message
                                await embed_message.edit(
                                    content=get_embed_header(timeframe),
                                    embed=player_embeds[timeframe],
                                    view=decision_view
                                )
                                
                                # Send the "Switched to X-day report" message
                                if interaction and not interaction.response.is_done():
                                    await interaction.response.send_message(
                                        f"Switched to {timeframe}-day report.", 
                                        ephemeral=True
                                    )
                                elif interaction:
                                    await interaction.followup.send(
                                        f"Switched to {timeframe}-day report.", 
                                        ephemeral=True
                                    )
                                
                                return True
                            else:
                                if interaction:
                                    if not interaction.response.is_done():
                                        await interaction.response.send_message(
                                            f"❌ Couldn't retrieve {timeframe}-day data.",
                                            ephemeral=True
                                        )
                                    else:
                                        await interaction.followup.send(
                                            f"❌ Couldn't retrieve {timeframe}-day data.",
                                            ephemeral=True
                                        )
                                return False
                        
                        async def prev_page_callback(interaction):
                            nonlocal current_timeframe_index
                            
                            # Go to previous timeframe
                            current_timeframe_index = (current_timeframe_index - 1) % len(timeframes)
                            await update_embed_display(interaction)
                        
                        async def next_page_callback(interaction):
                            nonlocal current_timeframe_index
                            
                            # Go to next timeframe
                            current_timeframe_index = (current_timeframe_index + 1) % len(timeframes)
                            await update_embed_display(interaction)
                        
                        # Function to check if all factions have declined
                        def all_factions_declined():
                            return all(decline_status.values())
                        
                        # Function to clean up messages when all factions have declined
                        async def cleanup_messages_if_all_declined():
                            if all_factions_declined():
                                # Delete the embed message with the player data
                                if embed_message:
                                    await embed_message.delete()
                                
                                # Delete the original notification message
                                await intro_message.delete()
                                
                                # Also disable all buttons since they've all been used
                                prev_button.disabled = True
                                next_button.disabled = True
                                recruit_button.disabled = True
                                fac3_decline_button.disabled = True
                                fac2_decline_button.disabled = True
                                fac1_decline_button.disabled = True
                                
                                # Try to update the embed view, but it might already be deleted
                                try:
                                    await embed_message.edit(view=decision_view)
                                except:
                                    pass
                        
                        async def recruit_callback(recruit_interaction):
                            # Create embed
                            embed = discord.Embed(
                                description=f"📩 [Send {author_name} a mail]({msg_url})\n"
                                            f"💬 [DM {author_name}]({dm_url})",
                                color=discord.Color.blue()  # You can change the color if needed
                            )

                            # Made visible to everyone (no ephemeral flag)
                            await recruit_interaction.response.send_message(
                                f"✅ **{recruit_interaction.user.display_name}** has chosen to recruit **[{author_name}]({dm_url})** [{author_id}]!",
                                embed=embed)
                            
                            # Always clean up all messages when recruited, regardless of decline status
                            if embed_message:
                                await embed_message.delete()
                            
                            await intro_message.delete()
                        
                        async def fac3_decline_callback(decline_interaction):
                            # Mark fac3 as having declined
                            decline_status["fac3"] = True
                            
                            # Disable this button after it's been pressed
                            fac3_decline_button.disabled = True
                            await embed_message.edit(view=decision_view)
                            
                            await decline_interaction.response.send_message(
                                f"❌ **{decline_interaction.user.display_name}** has declined to recruit **[{author_name}]({dm_url})** [{author_id}] to fac3.")
                            
                            # Only clean up if all factions have declined
                            await cleanup_messages_if_all_declined()
                        
                        async def fac2_decline_callback(decline_interaction):
                            # Mark fac2 as having declined
                            decline_status["fac2"] = True
                            
                            # Disable this button after it's been pressed
                            fac2_decline_button.disabled = True
                            await embed_message.edit(view=decision_view)
                            
                            await decline_interaction.response.send_message(
                                f"❌ **{decline_interaction.user.display_name}** has declined to recruit **[{author_name}]({dm_url})** [{author_id}] to fac2.")
                            
                            # Only clean up if all factions have declined
                            await cleanup_messages_if_all_declined()
                        
                        async def fac1_decline_callback(decline_interaction):
                            # Mark fac1 as having declined
                            decline_status["fac1"] = True
                            
                            # Disable this button after it's been pressed
                            fac1_decline_button.disabled = True
                            await embed_message.edit(view=decision_view)
                            
                            await decline_interaction.response.send_message(
                                f"❌ **{decline_interaction.user.display_name}** has declined to recruit **[{author_name}]({dm_url})** [{author_id}] to fac1.")
                            
                            # Only clean up if all factions have declined
                            await cleanup_messages_if_all_declined()
                        
                        # Create navigation buttons with informative labels
                        prev_index = (current_timeframe_index - 1) % len(timeframes)
                        next_index = (current_timeframe_index + 1) % len(timeframes)
                        prev_button = Button(label=f"←{timeframes[prev_index]}d", style=discord.ButtonStyle.secondary)
                        next_button = Button(label=f"{timeframes[next_index]}d→", style=discord.ButtonStyle.secondary)
                        
                        # Set all callbacks
                        prev_button.callback = prev_page_callback
                        next_button.callback = next_page_callback
                        recruit_button.callback = recruit_callback
                        fac3_decline_button.callback = fac3_decline_callback
                        fac2_decline_button.callback = fac2_decline_callback
                        fac1_decline_button.callback = fac1_decline_callback
                        
                        # Add buttons to the view in the specified order
                        decision_view.add_item(prev_button)
                        decision_view.add_item(next_button)
                        decision_view.add_item(recruit_button)
                        decision_view.add_item(fac3_decline_button)
                        decision_view.add_item(fac2_decline_button)
                        decision_view.add_item(fac1_decline_button)
                        
                        # Send the embed with decision buttons directly and store the message reference
                        embed_message = await channel.send(
                            get_embed_header('30'),
                            embed=default_embed, 
                            view=decision_view
                        )
                    else:
                        # Handle error case
                        await channel.send(f"❌ Couldn't retrieve player data for {author_name} [{author_id}].")
                        
                except Exception as e:
                    print(f"Error processing for guild {guild_id}, channel {channel_id}: {e}")
    
    except Exception as e:
        print(f"Error in check_recruitment_thread task: {e}")

@client.tree.command(name="enable_recruitment_tracking", description="Mirrors new posts from faction recruitment forum thread, and sends their data to discord")
async def enable_recruitment_tracking(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)

    #check if the user has a role id that matches the test roles
    if interaction.user.id != BOT_USER_ID:
        await interaction.response.send_message("❌ You do not have permission to use this command.", ephemeral=True)
        return
    
    
    # Always use the current channel
    target_channel = interaction.channel
    
    # Update target channels
    tracking_status["target_channels"][str(interaction.guild.id)] = target_channel.id
    
    # Use default interval
    interval_minutes = default_check_interval
    
    # Enable tracking if not already enabled
    tracking_status["enabled"] = True
    
    if not check_recruitment_thread.is_running():
        check_recruitment_thread.start()
    
    await interaction.followup.send(
        f"✅ Recruitment thread tracking enabled!\n"
        f"📋 Target channel: {target_channel.mention}\n"
        f"⏱️ Check interval: {interval_minutes} minutes",
        ephemeral=True
    )


@client.tree.command(name="disable_recruitment_tracking", description="Disables the recruitment thread tracking")
async def disable_recruitment_tracking(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)

   
   #check if the user has a role id that matches the test roles
    if interaction.user.id != BOT_USER_ID:
        await interaction.response.send_message("❌ You do not have permission to use this command.", ephemeral=True)
        return
    

    
    # Remove this guild from target channels
    if str(interaction.guild.id) in tracking_status["target_channels"]:
        del tracking_status["target_channels"][str(interaction.guild.id)]
    
    # If no more target channels, stop the task
    if not tracking_status["target_channels"]:
        tracking_status["enabled"] = False
        if check_recruitment_thread.is_running():
            check_recruitment_thread.cancel()
    
    await interaction.followup.send("✅ Recruitment thread tracking disabled for this server.", ephemeral=True)


@client.tree.command(name="recruitment_tracking_status", description="Shows the current status of recruitment thread tracking")
async def recruitment_tracking_status(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    
    #check if the user has a role id that matches the test roles
    if interaction.user.id != BOT_USER_ID:
        await interaction.response.send_message("❌ You do not have permission to use this command.", ephemeral=True)
        return
    
    # Build status message
    status = "🟢 Enabled" if tracking_status["enabled"] else "🔴 Disabled"
    interval = f"{tracking_status['interval_minutes']} minutes"
    
    last_check = "Never"
    if tracking_status["last_check_time"]:
        time_diff = int(time.time()) - tracking_status["last_check_time"]
        last_check = f"{time_diff // 60} minutes ago"
    
    last_post = "Never"
    if tracking_status["last_post_time"]:
        last_post_date = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(tracking_status["last_post_time"]))
        last_post = last_post_date
    
    # Get channel info for this guild
    channel_info = "None"
    if str(interaction.guild.id) in tracking_status["target_channels"]:
        channel_id = tracking_status["target_channels"][str(interaction.guild.id)]
        channel = interaction.guild.get_channel(channel_id)
        channel_info = channel.mention if channel else f"Unknown (ID: {channel_id})"
    
    # Get recent authors
    recent_authors = "None"
    if tracked_authors:
        recent_authors = ", ".join([f"{id}" for id in tracked_authors])
    
    embed = discord.Embed(
        title="Recruitment Thread Tracking Status",
        color=discord.Color.blue()
    )
    
    embed.add_field(name="Status", value=status, inline=True)
    embed.add_field(name="Check Interval", value=interval, inline=True)
    embed.add_field(name="Last Check", value=last_check, inline=True)
    embed.add_field(name="Last Post Time", value=last_post, inline=True)
    embed.add_field(name="Thread ID", value=thread_id, inline=True)
    embed.add_field(name="Target Channel", value=channel_info, inline=False)
    embed.add_field(name="Recently Processed Authors", value=f"```{recent_authors}```", inline=False)
    
    await interaction.followup.send(embed=embed, ephemeral=True)


# Function to initialize the tracking on bot startup
async def setup_recruitment_tracking():
    """Initialize the recruitment tracking system when the bot starts"""
    # Wait a bit to ensure the bot is fully connected
    await asyncio.sleep(10)
    
    # If tracking was enabled before restart, restart it
    if tracking_status["enabled"] and tracking_status["target_channels"]:
        check_recruitment_thread.start()


################################################ [SC] Live Faction Tables ################################################
################################################ [SC] Live Faction Tables ################################################
API_CONCURRENCY_LIMIT = 50  # Adjust if needed
semaphore = asyncio.Semaphore(API_CONCURRENCY_LIMIT)

FACTION_DETAILS = {
    "fac1":  {"name": "fac1",   "color": 0x3498db, "key_rotator": fac1_key_rotator, "thumbnail": "icon_url"},
    "fac2":  {"name": "fac2",  "color": 0xff0000, "key_rotator": fac2_key_rotator, "thumbnail": "icon_url"},
    "fac3": {"name": "fac3", "color": 0x2ecc71, "key_rotator": fac3_key_rotator, "thumbnail": "icon_url"},
}

combined_embed_img = "embded_url"


# Stats to display and their readable names
STATS = {
    "xanax_od": "Xanax Taken (OD Adjusted)",
    "refills": "Energy Refills",
    "rankedwarhits": "Ranked War Hits",
    "energydrinkused": "Energy Drinks Used",
    "statenhancersused": "Stat Enhancers Used",
    "overdosed": "Overdoses",
    "useractivity": "Hours Active",
}

class XLSXReportGenerator:
    """Generates and stores the XLSX report in memory for quick retrieval."""
    def __init__(self, data, days):
        self.data = data
        self.days = days
        self.calculated_scores = {}  # Store calculated scores for use in embeds
        self.xlsx_file = self.generate_xlsx_report()

    def generate_xlsx_report(self):
        """Create an in-memory XLSX report for factions."""
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "Comparison Report"

        # Updated Headers (Added Weighted Score column)
        headers = ["Faction", "Name", "Xanax Taken", "Xanax Taken (OD Adjusted)",
                "Energy Refills", "Ranked War Hits", "Energy Drinks Used",
                "Stat Enhancers Used", "Overdoses", "Hours Active", "Weighted Score"]
        worksheet.append(headers)

        # Populate data
        for stats in self.data.values():
            xanax_taken = stats["xanax_od"]
            adjusted_xanax = xanax_taken + stats["overdosed"] * 2
            hours_active = round(stats["useractivity"], 2)
            
            # NEW WEIGHTED SCORE FORMULA WITH MODIFIERS
            weighted_score = (
                (adjusted_xanax * 2.0) +                    # Xanax x2
                (stats["refills"] * 1.75) +                 # E-refills x1.75
                (stats["rankedwarhits"] * 1.5) +            # RW hits x1.5
                (stats["energydrinkused"] * 1.25) +         # E-cans x1.25
                (stats["statenhancersused"] * 1.25) +       # SE x1.25
                (hours_active * 1.0)                        # Active hours x1
            )
            weighted_score = round(weighted_score, 1)  # Round to 1 decimal place
            
            # Store the calculated values for this member
            self.calculated_scores[stats["name"]] = {
                "weighted_score": weighted_score,
                "member_data": stats
            }

            row = [
                stats["faction_name"],      # Faction Name
                stats["name"],              # Name
                xanax_taken,                # Unadjusted Xanax Taken
                adjusted_xanax,             # OD-Adjusted Xanax Taken
                stats["refills"],           # Energy Refills
                stats["rankedwarhits"],     # Ranked War Hits
                stats["energydrinkused"],   # Energy Drinks Used
                stats["statenhancersused"], # Stat Enhancers Used
                stats["overdosed"],         # Overdoses
                hours_active,               # Hours Active
                weighted_score              # Weighted Score
            ]
            worksheet.append(row)

        # Apply formatting and sorting
        self._format_worksheet(worksheet)
        
        # Generate date range for the filename
        today = datetime.today()
        start_date = today - timedelta(days=self.days)

        formatted_start = start_date.strftime('%d-%b')  # Example: 26-Jan
        formatted_end = today.strftime('%d-%b')         # Example: 26-Feb
        file_name = f"elemental_family_member_data_{formatted_start}_to_{formatted_end}.xlsx"

        # Save file to memory
        file_stream = io.BytesIO()
        workbook.save(file_stream)
        file_stream.seek(0)  # Reset file pointer
        self.file_name = file_name  # Store filename for reference
        return file_stream
    
    def _format_worksheet(self, worksheet):
        """Apply formatting to the worksheet and sort by weighted score."""
        # Get the number of rows and columns
        max_row = worksheet.max_row
        max_col = worksheet.max_column
        
        # Format the header row
        for col in range(1, max_col + 1):
            cell = worksheet.cell(row=1, column=col)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="E0E0E0", end_color="E0E0E0", fill_type="solid")
        
        # Sort by weighted score (descending)
        # Skip header row (start at row 2)
        data_rows = []
        for row in range(2, max_row + 1):
            row_data = []
            for col in range(1, max_col + 1):
                row_data.append(worksheet.cell(row=row, column=col).value)
            data_rows.append(row_data)
        
        # Sort by weighted score (column 11) in descending order
        data_rows.sort(key=lambda x: x[10], reverse=True)
        
        # Write sorted data back to worksheet
        for row_idx, row_data in enumerate(data_rows, 2):
            for col_idx, value in enumerate(row_data, 1):
                worksheet.cell(row=row_idx, column=col_idx, value=value)
        
        # Auto-size columns
        for column in worksheet.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2)
            worksheet.column_dimensions[column_letter].width = adjusted_width

class PaginatedFactionView(discord.ui.View):
    """View with buttons to navigate stats and download XLSX for the combined embed only."""
    
    def __init__(self, client, all_data, xlsx_generator):
        super().__init__(timeout=None)
        self.client = client
        self.all_data = all_data
        self.xlsx_generator = xlsx_generator
        self.current_stat_index = -1  # Start with Weighted Score (-1)
        self.stat_keys = list(STATS.keys())
        self.total_pages = len(self.stat_keys) + 1  # Add 1 for the weighted score page

        # Add the "Download XLSX" button
        button = discord.ui.Button(label="📄 Download XLSX", style=discord.ButtonStyle.secondary)
        button.callback = self.download_xlsx
        self.add_item(button)

    @discord.ui.button(label="← Previous Stat", style=discord.ButtonStyle.primary)
    async def previous_stat_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Navigate to the previous stat, including weighted score."""
        # Decrement and wrap around if needed
        if self.current_stat_index <= -1:
            # If at weighted score (-1), go to last stat
            self.current_stat_index = len(self.stat_keys) - 1
        else:
            self.current_stat_index -= 1
            # If we've gone below 0 (after decrementing), wrap to weighted score
            if self.current_stat_index < 0:
                self.current_stat_index = -1
                
        await self.update_embed(interaction)

    @discord.ui.button(label="Next Stat →", style=discord.ButtonStyle.primary)
    async def next_stat_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Navigate to the next stat, including weighted score."""
        # Increment and wrap around if needed
        if self.current_stat_index >= len(self.stat_keys) - 1:
            # If at last stat, go to weighted score
            self.current_stat_index = -1
        else:
            self.current_stat_index += 1
            
        await self.update_embed(interaction)

    async def update_embed(self, interaction: discord.Interaction):
        """Update the embed to reflect the current selected stat."""
        await interaction.response.defer()
        
        if self.current_stat_index == -1:
            # Use weighted scores directly from the XLSX generator
            # This ensures consistency between XLSX and embed
            combined_embed = await create_combined_embed_from_xlsx(self.xlsx_generator)
        else:
            # Regular stat page
            stat_key = self.stat_keys[self.current_stat_index]
            top_members = get_top_members(self.all_data, faction_id=None, stat=stat_key, limit=20)
            combined_embed = await create_combined_embed(top_members, stat=stat_key)

        await interaction.edit_original_response(embed=combined_embed, view=self)

    async def download_xlsx(self, interaction: discord.Interaction):
        """Send the pre-generated XLSX report."""
        await interaction.response.defer()

        try:
            file = discord.File(fp=self.xlsx_generator.xlsx_file, filename=self.xlsx_generator.file_name)

            await interaction.followup.send(
                content="📊 Here is the full faction comparison report:",
                file=file
            )
            print(f"✅ Successfully sent {self.xlsx_generator.file_name}")

        except Exception as e:
            print(f"❌ Error sending XLSX: {e}")
            await interaction.followup.send(content=f"❌ Failed to send XLSX: {e}")

async def create_faction_embed(faction_id, faction_name, top_members, stat):
    """Create an embed for a specific faction with the correct colors and images."""
    color = FACTION_DETAILS[faction_id]["color"]
    thumbnail_url = FACTION_DETAILS[faction_id]["thumbnail"]
    
    embed = discord.Embed(
        title=f"Top 10 {STATS[stat]} - {faction_name.capitalize()}",
        description="Last 30 days performance",
        color=color
    )

    # Create an embed with faction-specific customization
    if faction_name == "fac1":
        icon = fac1_icon
        
    elif faction_name == "fac2":
        icon = fac2_icon
      
    elif faction_name == "fac3":
        icon = fac3_icon
        
   

    # Add footer with icon
    embed.set_footer(
        text=f"Last updated: {time.strftime('%Y-%m-%d')}",
        icon_url=icon  # Uses faction thumbnail as footer icon
    )

    # Add top members
    for i, (member_id, member_data) in enumerate(top_members, 1):
        stat_value = f"{member_data[stat]:,}" if stat != "useractivity" else f"{member_data[stat]:.1f} hours"
        embed.add_field(name=f"{i}. {member_data['name']}", value=stat_value, inline=False)

    return embed

async def create_combined_embed(top_members, stat=None, is_weighted_score=False):
    """Create an embed for all factions combined with tabular formatting."""

    if is_weighted_score:
        title = "Top 20 Weighted Score"
        description = "Last 30 Days"
        color = 0x9b59b6  
    else:
        if stat is None:
            stat = "xanax_od"  # Default stat to prevent errors

        title = f"Top 20 {STATS[stat]}"
        description = f"Last 30 Days"
        color = 0x3498db  # Default blue for normal stat pages

    embed = discord.Embed(
        title=title,
        description=description,
        color=color
    )
    
    if is_weighted_score:
        # Calculate weighted scores with NEW FORMULA
        weighted_scores = []
        for member_id, member_data in top_members:
            xanax_taken = member_data.get("xanax_od", 0)
            overdoses = member_data.get("overdosed", 0)
            adjusted_xanax = xanax_taken + (overdoses * 2)
            
            refills = member_data.get("refills", 0)
            rankedwarhits = member_data.get("rankedwarhits", 0)
            energydrinkused = member_data.get("energydrinkused", 0)
            statenhancersused = member_data.get("statenhancersused", 0)
            hours_active = member_data.get("useractivity", 0)
            
            # NEW WEIGHTED SCORE FORMULA WITH MODIFIERS
            weighted_score = (
                (adjusted_xanax * 2.0) +            # Xanax x2
                (refills * 1.75) +                  # E-refills x1.75
                (rankedwarhits * 1.5) +             # RW hits x1.5
                (energydrinkused * 1.25) +          # E-cans x1.25
                (statenhancersused * 1.25) +        # SE x1.25
                (hours_active * 1.0)                # Active hours x1
            )
            weighted_score = round(weighted_score, 1)  # Round to 1 decimal place
            weighted_scores.append((member_id, member_data, weighted_score))
        
        # Sort by weighted score
        weighted_scores.sort(key=lambda x: x[2], reverse=True)
        
        # Create the table-like format
        table_content = "```\nRank | Name | Score | Faction\n"
        table_content += "-" * 45 + "\n"
        
        for i, (member_id, member_data, weighted_score) in enumerate(weighted_scores[:20], 1):
            faction_name = member_data['faction_name'].capitalize()
            member_name = member_data['name']
            
            table_content += f"{i:2d} | {member_name[:15]:<15} | {weighted_score:5.1f} | {faction_name}\n"
        
        table_content += "```"
        
        embed.description = table_content

    else:
        # Create the table-like format for other stats
        table_content = "```\nRank | Name | Value | Faction\n"
        table_content += "-" * 45 + "\n"
        
        for i, (member_id, member_data) in enumerate(top_members[:20], 1):
            faction_name = member_data['faction_name'].capitalize()
            member_name = member_data['name']
            
            # Format the stat value appropriately
            if stat == "useractivity":
                stat_value = f"{member_data[stat]:.1f} hrs"
            else:
                stat_value = f"{member_data[stat]:,}"
            
            table_content += f"{i:2d} | {member_name[:15]:<15} | {stat_value:>7} | {faction_name}\n"
        
        table_content += "```"
        
        embed.description = table_content
    
    embed.set_footer(text=f"Last updated: {time.strftime('%Y-%m-%d')}",
                    icon_url=elemental_icon)
    
    return embed

async def create_combined_embed_from_xlsx(xlsx_generator):
    """Create an embed using the precalculated weighted scores from the XLSX generator."""
    
    title = "Top 20 Weighted Score"
    description = "Last 30 Days"
    color = 0x9b59b6  

    embed = discord.Embed(
        title=title,
        description=description,
        color=color
    )
    
    # Sort the members by weighted score
    sorted_members = sorted(
        xlsx_generator.calculated_scores.items(), 
        key=lambda x: x[1]["weighted_score"], 
        reverse=True
    )
    
    # Create the table-like format
    table_content = "```\nRank | Name | Score | Faction\n"
    table_content += "-" * 45 + "\n"
    
    for i, (member_name, data) in enumerate(sorted_members[:20], 1):
        weighted_score = data["weighted_score"]
        faction_name = data["member_data"]['faction_name'].capitalize()
        
        table_content += f"{i:2d} | {member_name[:15]:<15} | {weighted_score:5.1f} | {faction_name}\n"
    
    table_content += "```"
    
    embed.description = table_content
    
    embed.set_footer(text=f"Last updated: {time.strftime('%Y-%m-%d')}",
                    icon_url=combined_embed_img)
    
    return embed

def get_top_members(data, faction_id=None, stat="xanax_od", limit=20):
    """Get top members for a specific stat, optionally filtered by faction."""
    filtered_data = {id: info for id, info in data.items() if info["faction_id"] == faction_id} if faction_id else data
    return sorted(filtered_data.items(), key=lambda x: x[1][stat], reverse=True)[:limit]

def create_progress_bar(current_cycle):
    """
    Create a simple animated progress bar that cycles through 4 states.
    
    :param current_cycle: Current cycle number (0-3)
    :return: Formatted emoji progress bar string.
    """
    progress_states = [
        "🟦⬜⬜⬜",
        "🟦🟦⬜⬜",
        "🟦🟦🟦⬜",
        "🟦🟦🟦🟦"
    ]
    return progress_states[current_cycle % 4]

async def fetch_member_data(session, member_id, days_selected, key_rotator):
    """Fetch a member's data while respecting API rate limits."""
    async with semaphore:  # Limits the number of concurrent requests
        try:
            key = await key_rotator.get_key()
            days_selected_api = (
                f"https://api.torn.com/user/{member_id}?selections=personalstats"
                f"&stat=xantaken,refills,rankedwarhits,energydrinkused,statenhancersused,overdosed,useractivity"
                f"&timestamp={days_selected}&key={key}"
            )
            current_day_api = (
                f"https://api.torn.com/user/{member_id}?selections=personalstats"
                f"&stat=xantaken,refills,rankedwarhits,energydrinkused,statenhancersused,overdosed,useractivity"
                f"&key={key}"
            )

            async with session.get(days_selected_api) as days_selected_response, session.get(current_day_api) as current_day_response:
                if days_selected_response.status != 200 or current_day_response.status != 200:
                    print(f"❌ Failed request for member {member_id}")
                    print(f"🔗 {days_selected_api} - Status: {days_selected_response.status}")
                    print(f"🔗 {current_day_api} - Status: {current_day_response.status}")
                    return None

                days_selected_data = await days_selected_response.json()
                current_day_data = await current_day_response.json()

                if "personalstats" not in days_selected_data or "personalstats" not in current_day_data:
                    print(f"⚠️ Missing 'personalstats' for member {member_id}")
                    print(f"📜 API Response (days_selected): {str(days_selected_data)[:200]}")
                    print(f"📜 API Response (current_day): {str(current_day_data)[:200]}")
                    return None

                # Calculate differences
                differences = {
                    stat: current_day_data["personalstats"].get(stat, 0) - days_selected_data["personalstats"].get(stat, 0)
                    for stat in ["xantaken", "refills", "rankedwarhits", "energydrinkused", "statenhancersused", "overdosed", "useractivity"]
                }

                # Calculate adjusted xanax (OD adjusted)
                xanax_od = differences["xantaken"] + differences["overdosed"] * 2

                # Convert activity seconds to hours
                hours_active = round(differences["useractivity"] / 3600, 2)

                return {
                    "member_id": member_id,
                    "xanax_od": xanax_od,
                    "refills": differences["refills"],
                    "rankedwarhits": differences["rankedwarhits"],
                    "energydrinkused": differences["energydrinkused"],
                    "statenhancersused": differences["statenhancersused"],
                    "overdosed": differences["overdosed"],
                    "useractivity": hours_active
                }
        except Exception as e:
            print(f"❌ Error fetching data for member {member_id}: {e}")
            return None

async def gather_monthly_tables_data(interaction=None, days=30):
    """Efficiently gather and process monthly tables data with concurrent API calls."""
    global FACTION_DATA_CACHE
    start_time = time.time()
    progress_cycle = 0

    today = int(time.time())
    days_selected = today - (days * 24 * 3600)
    processed_data = {}
    failed_members_list = []

    print("🔍 FACTION_DATA_CACHE before update:", FACTION_DATA_CACHE)

    async def process_faction(faction_id, faction_info):
        if not faction_info or "name" not in faction_info:
            print(f"⚠️ Missing 'name' in faction_info for ID {faction_id}: {faction_info}")
            return

        faction_name = faction_info["name"].capitalize()
        key_rotator = faction_info["key_rotator"]

        async with aiohttp.ClientSession() as session:
            faction_api_url = f"https://api.torn.com/faction/{faction_id}?selections=basic&key={await key_rotator.get_key()}"
            async with session.get(faction_api_url) as faction_response:
                if faction_response.status != 200:
                    print(f"❌ Failed to fetch faction data for {faction_name} (HTTP {faction_response.status})")
                    return

                faction_data = await faction_response.json()

                if "members" not in faction_data:
                    print(f"❌ Missing 'members' key in API response for {faction_name}")
                    return

                members = faction_data["members"]

                tasks = [
                    asyncio.shield(fetch_member_data(session, member_id, days_selected, key_rotator))
                    for member_id in members
                ]

                results = await asyncio.gather(*tasks)

                for member_data in filter(None, results):
                    member_data["name"] = members[member_data["member_id"]]["name"]
                    member_data["faction_name"] = faction_name
                    member_data["faction_id"] = faction_id  # Add this line
                    processed_data[member_data["member_id"]] = member_data
                    
                print(f"✅ Completed processing {faction_name} ({len(members)} members)")



    # Process all factions concurrently
    await asyncio.gather(*[process_faction(fid, FACTION_DETAILS.get(fid)) for fid in FACTION_DETAILS])

    end_time = time.time()
    total_time = round(end_time - start_time, 2)
    print(f"✅ Monthly tables data collection complete in {total_time} seconds")

    FACTION_DATA_CACHE = processed_data.copy()
    print("📂 FACTION_DATA_CACHE after update:", FACTION_DATA_CACHE)
    return processed_data

# This is the new View class for graph pagination
class GraphPaginationView(discord.ui.View):
    """View with buttons to navigate through different graph types"""
    
    def __init__(self, client, all_data, faction_details, xlsx_generator=None):
        super().__init__(timeout=None)
        self.client = client
        self.all_data = all_data
        self.xlsx_generator = xlsx_generator
        self.graph_generator = FactionGraphGenerator(faction_details)
        
        # Process data for graphs
        self.graph_data = self.graph_generator.process_data_for_graphs(all_data)
        
        # Graph types to cycle through
        self.graph_types = [
            "xanax_daily",
            "refills_daily", 
            "hours_active_daily",
            "weighted_score",
            "xanax_distribution"
        ]
        self.current_graph_index = 0
        self.graph_titles = {
            "xanax_daily": "Average Daily Xanax",
            "refills_daily": "Average Daily Refill", 
            "hours_active_daily": "Average Hours Active Daily",
            "weighted_score": "Weighted Score",
            "xanax_distribution": "Xanax Usage Distribution"
        }
        
        # Add download button if xlsx_generator is provided
        if xlsx_generator:
            button = discord.ui.Button(label="📄 Download XLSX", style=discord.ButtonStyle.secondary)
            button.callback = self.download_xlsx
            self.add_item(button)
    
    @discord.ui.button(label="← Previous Graph", style=discord.ButtonStyle.primary)
    async def previous_graph_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Navigate to the previous graph"""
        # Decrement and wrap around if needed
        self.current_graph_index = (self.current_graph_index - 1) % len(self.graph_types)
        await self.update_graph(interaction)
    
    @discord.ui.button(label="Next Graph →", style=discord.ButtonStyle.primary)
    async def next_graph_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Navigate to the next graph"""
        # Increment and wrap around if needed
        self.current_graph_index = (self.current_graph_index + 1) % len(self.graph_types)
        await self.update_graph(interaction)
    
    async def download_xlsx(self, interaction: discord.Interaction):
        """Send the pre-generated XLSX report."""
        await interaction.response.defer()

        try:
            file = discord.File(fp=self.xlsx_generator.xlsx_file, filename=self.xlsx_generator.file_name)

            await interaction.followup.send(
                content="📊 Here is the full faction comparison report:",
                file=file
            )
            print(f"✅ Successfully sent {self.xlsx_generator.file_name}")

        except Exception as e:
            print(f"❌ Error sending XLSX: {e}")
            await interaction.followup.send(content=f"❌ Failed to send XLSX: {e}")
    
    async def update_graph(self, interaction: discord.Interaction):
        """Update the embed with the current graph"""
        await interaction.response.defer()
        
        # Get current graph type
        current_type = self.graph_types[self.current_graph_index]
        
        # Generate the graph file
        graph_file = self.graph_generator.generate_graph(current_type, self.graph_data)
        
        # Create embed for the graph
        embed = discord.Embed(
            title=self.graph_titles[current_type],
            description="Faction Comparison (Last 30 Days)",
            color=0x9b59b6  
        )
        
        # Add footer
        embed.set_footer(text=f"Graph {self.current_graph_index + 1}/{len(self.graph_types)} | Last updated: {time.strftime('%Y-%m-%d')}")
        
        # Edit the message with new embed and file
        await interaction.edit_original_response(embed=embed, attachments=[graph_file], view=self)

# Now modify your enable_monthly_tables command to include a graphs option
@client.tree.command(name="enable_monthly_tables")
@app_commands.choices(view=[
    app_commands.Choice(name="fac1", value="fac1"),
    app_commands.Choice(name="fac2", value="fac2"),
    app_commands.Choice(name="fac3", value="fac3"),
    app_commands.Choice(name="Combined", value="Combined"),
    app_commands.Choice(name="Graphs", value="Graphs")  # Add this new option
])
async def enable_monthly_tables(interaction: discord.Interaction, view: discord.app_commands.Choice[str]):
    """Enables monthly tracking tables with optional faction-specific views."""
    await interaction.response.defer()
    selected_view = view.value
    print(f"FACTION_DATA_CACHE structure: {FACTION_DATA_CACHE}")

    try:
        # Initialize all_data
        all_data = {}
        
        # Gather data if not cached
        if FACTION_DATA_CACHE and all("faction_name" in data for data in FACTION_DATA_CACHE.values()):
            all_data = FACTION_DATA_CACHE
        else:
            print("Fetching new data because some members might be missing faction names.")
            all_data = await gather_monthly_tables_data(interaction)
            FACTION_DATA_CACHE.update(all_data)

        # Map faction names to IDs
        faction_name_to_id = {details["name"]: fid for fid, details in FACTION_DETAILS.items()}
        
        # Update cache entries with faction_id if missing
        for member_id, data in all_data.items():
            if "faction_name" in data and "faction_id" not in data:
                data["faction_id"] = faction_name_to_id.get(data["faction_name"])

        # Verify `faction_name` exists in processed data
        missing_faction_names = [m_id for m_id, m_data in all_data.items() if "faction_name" not in m_data]
        if missing_faction_names:
            print(f"⚠️ Warning: Some members are missing faction names: {missing_faction_names[:10]}")

        # Generate XLSX report
        xlsx_generator = XLSXReportGenerator(all_data, days=30)

        # Determine which view to show
        if selected_view.lower() == "graphs":
            # Create the graph view
            graph_view = GraphPaginationView(interaction.client, all_data, FACTION_DETAILS, xlsx_generator)
            
            # Initial graph is xanax_daily
            initial_graph_file = graph_view.graph_generator.generate_graph(
                "xanax_daily", 
                graph_view.graph_data
            )

            # Create initial embed
            graph_embed = discord.Embed(
                title="Average Daily Xanax",
                description="Faction Comparison (Last 30 Days)",
                color=0x9b59b6
            )
            graph_embed.set_footer(text=f"Graph 1/{len(graph_view.graph_types)} | Last updated: {time.strftime('%Y-%m-%d')}")

            # Send the initial embed with the first graph
            graph_message = await interaction.followup.send(embed=graph_embed, file=initial_graph_file, view=graph_view)
            
            # Save message ID for potential update loop
            global graph_message_id
            graph_message_id = graph_message.id
            
        elif selected_view.lower() == "combined":
            # Existing combined view logic...
            combined_view = PaginatedFactionView(interaction.client, all_data, xlsx_generator)
            combined_embed = await create_combined_embed_from_xlsx(xlsx_generator)
            embed_message = await interaction.followup.send(embed=combined_embed, view=combined_view)
            global embed_message_id
            embed_message_id = embed_message.id
            client.loop.create_task(daily_update_loop(interaction.channel.id))
            
        else:
            # Existing faction-specific view logic...
            faction_id = next(
                (fid for fid, details in FACTION_DETAILS.items()
                if details["name"].lower() == selected_view.lower()),
                None
            )
            
            if not faction_id:
                await interaction.followup.send(f"❌ Could not find faction: {selected_view}")
                return
                
            # Proceed with existing faction view implementation...
            # (Rest of your existing code)

    except Exception as e:
        print(f"❌ Error in enable_monthly_tables: {e}")
        await interaction.followup.send(content=f"❌ An error occurred: {e}")

# Enhanced FactionGraphGenerator class with prettier graphs
class FactionGraphGenerator:
    """Generates visual graphs for faction statistics"""
    
    def __init__(self, faction_details):
        self.faction_details = faction_details
        # Will use only these three factions as requested
        self.target_factions = ["fac1", "fac2", "fac3"]
        
    def process_data_for_graphs(self, all_data, days=30):
        """Process raw faction data into a format suitable for graphs"""
        processed_data = {
            "xanax_daily": {},
            "refills_daily": {},
            "hours_active_daily": {},
            "weighted_score": {},
            "xanax_distribution": {}
        }
        
        # Store all_data for use in _create_stacked_bar
        self.all_data = all_data
        
        # Calculate faction averages
        faction_totals = {}
        faction_member_counts = {}
        
        for member_id, member_data in all_data.items():
            faction_name = member_data.get("faction_name")
            
            # Skip if not one of our target factions
            if faction_name not in self.target_factions:
                continue
                
            # Initialize faction counters if not exists
            if faction_name not in faction_totals:
                faction_totals[faction_name] = {
                    "xanax_od": 0,
                    "refills": 0,
                    "rankedwarhits": 0,
                    "energydrinkused": 0,
                    "statenhancersused": 0,
                    "useractivity": 0,
                    "xanax_high": 0,  # ≥3 per day
                    "xanax_mid_high": 0,  # 2.5-3 per day
                    "xanax_mid_low": 0,  # 2-2.5 per day
                    "xanax_low": 0,  # <2 per day
                    "weighted_score": 0
                }
                faction_member_counts[faction_name] = 0
            
            # Add to totals
            faction_member_counts[faction_name] += 1
            
            # Calculate daily xanax
            xanax_taken = member_data.get("xanax_od", 0)
            overdoses = member_data.get("overdosed", 0)
            adjusted_xanax = xanax_taken + (overdoses * 2)
            xanax_daily = adjusted_xanax / days
            faction_totals[faction_name]["xanax_od"] += xanax_daily
            
            # Categorize xanax usage
            if xanax_daily >= 3:
                faction_totals[faction_name]["xanax_high"] += 1
            elif xanax_daily >= 2.5:
                faction_totals[faction_name]["xanax_mid_high"] += 1
            elif xanax_daily >= 2:
                faction_totals[faction_name]["xanax_mid_low"] += 1
            else:
                faction_totals[faction_name]["xanax_low"] += 1
            
            # Add refills (per day)
            faction_totals[faction_name]["refills"] += member_data.get("refills", 0) / days
            
            # Add ranked war hits (per day)
            faction_totals[faction_name]["rankedwarhits"] += member_data.get("rankedwarhits", 0) / days
            
            # Add energy drinks used (per day)
            faction_totals[faction_name]["energydrinkused"] += member_data.get("energydrinkused", 0) / days
            
            # Add stat enhancers used (per day)
            faction_totals[faction_name]["statenhancersused"] += member_data.get("statenhancersused", 0) / days
            
            # Add hours active (per day)
            faction_totals[faction_name]["useractivity"] += member_data.get("useractivity", 0) / days
            
            # NEW WEIGHTED SCORE FORMULA WITH MODIFIERS
            weighted_score = (
                (adjusted_xanax * 2.0) +                              # Xanax x2
                (member_data.get("refills", 0) * 1.75) +              # E-refills x1.75
                (member_data.get("rankedwarhits", 0) * 1.5) +         # RW hits x1.5
                (member_data.get("energydrinkused", 0) * 1.25) +      # E-cans x1.25
                (member_data.get("statenhancersused", 0) * 1.25) +    # SE x1.25
                (member_data.get("useractivity", 0) * 1.0)            # Active hours x1
            )
            daily_weighted_score = weighted_score / days
            faction_totals[faction_name]["weighted_score"] += daily_weighted_score
        
        # Calculate averages
        for faction_name, totals in faction_totals.items():
            members = faction_member_counts[faction_name]
            if members > 0:
                processed_data["xanax_daily"][faction_name] = round(totals["xanax_od"] / members, 2)
                processed_data["refills_daily"][faction_name] = round(totals["refills"] / members, 3)
                processed_data["hours_active_daily"][faction_name] = round(totals["useractivity"] / members, 3)
                processed_data["weighted_score"][faction_name] = round(totals["weighted_score"] / members, 2)
                
                # Calculate percentages for xanax distribution
                processed_data["xanax_distribution"][faction_name] = {
                    "high": round(totals["xanax_high"] / members * 100),
                    "mid_high": round(totals["xanax_mid_high"] / members * 100),
                    "mid_low": round(totals["xanax_mid_low"] / members * 100),
                    "low": round(totals["xanax_low"] / members * 100)
                }
        
        return processed_data
    
    def generate_graph(self, graph_type, data):
        """Generate a specific graph based on type and return the file object"""
        plt.figure(figsize=(10, 6))
        
        # Get short labels for factions
        short_labels = {
            "fac1": "fac1",
            "fac2": "fac2",
            "fac3": "fac3"
        }
        
        # Get faction hex colors from faction_details
        faction_colors = {}
        for fid, details in self.faction_details.items():
            if details["name"] in self.target_factions:
                # Convert Discord color integer to hex
                hex_color = f"#{details['color']:06x}"
                faction_colors[details["name"]] = hex_color
        
        # Generate appropriate graph based on type
        if graph_type == "xanax_distribution":
            # Handle stacked bar chart separately
            file = self._create_stacked_bar(data["xanax_distribution"], short_labels)
        else:
            # Handle regular bar charts
            if graph_type == "xanax_daily":
                title = "Average Daily Xanax"
            elif graph_type == "refills_daily":
                title = "Average Daily Refill"
            elif graph_type == "hours_active_daily":
                title = "Average Hours Active Daily"
            elif graph_type == "weighted_score":
                title = "Weighted Score"
            else:
                title = "Faction Statistics"
            
            file = self._create_bar_graph(data[graph_type], title, short_labels, faction_colors)
        
        return file
    
    def _create_bar_graph(self, data, title, short_labels, faction_colors):
        """Create a bar graph for a given statistic"""
        # Set a clean, professional style
        plt.style.use('ggplot')
        
        # Create figure with better aspect ratio
        fig, ax = plt.subplots(figsize=(10, 6))
        fig.patch.set_facecolor('#e0e0e0')  # Light gray background
        ax.set_facecolor('#d0d0d0')  # Slightly darker for plot area
        
        # Sort factions by value to match your examples
        factions = sorted(data.keys(), key=lambda x: data[x])
        values = [data[faction] for faction in factions]
        labels = [short_labels[faction] for faction in factions]
        
        # Map faction colors to professional scheme while maintaining identity
        professional_colors = {
            "fac1": "#2ecc71",  # Green
            "fac2": "#3498db",    # Blue
            "fac3": "#e74c3c"    # Red
        }
        
        colors = [professional_colors[faction] for faction in factions]
        
        # Create the bar chart with narrower bars
        bars = ax.bar(
            labels, 
            values, 
            color=colors,
            edgecolor='#505050',
            width=0.4,  # Narrower bars
            linewidth=0.8,
            alpha=0.9,
            zorder=3
        )
        
        # Add value labels on top of bars with enhanced styling
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width()/2., 
                height + (max(values) * 0.02),
                f'{height:.2f}', 
                ha='center', 
                va='bottom',
                fontsize=10,
                fontweight='bold',
                color='#303030'
            )
        
        # Set chart styling with professional grid and labels
        ax.set_title(title, fontsize=16, pad=15, color='#303030', fontweight='bold')
        ax.grid(axis='y', linestyle='-', alpha=0.3, color='#606060', zorder=0)
        ax.tick_params(axis='both', colors='#303030', labelsize=10)
        
        # Clean up the spines
        for spine in ax.spines.values():
            spine.set_color('#808080')
            spine.set_linewidth(0.8)
        
        # Set y-axis to start from 0
        ax.set_ylim(0, max(values) * 1.15)  # Add 15% padding to the top
        ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
        
        plt.tight_layout()
        
        # Save to bytes buffer with higher DPI
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=120, bbox_inches='tight')
        buf.seek(0)
        plt.close(fig)
        
        return discord.File(buf, filename=f"{title.lower().replace(' ', '_')}.png")
    
    def _create_stacked_bar(self, data, short_labels):
        """Create a stacked bar chart for Xanax distribution using absolute member counts"""
        # Set a clean, professional style
        plt.style.use('ggplot')
        
        # Create figure with better aspect ratio
        fig, ax = plt.subplots(figsize=(10, 6))
        fig.patch.set_facecolor('#e6e6e6')  # Light gray background
        ax.set_facecolor('#e6e6e6')  # Same background for plot area
        
        # Sort factions by short label (fac1, fac2, fac3)
        factions = sorted(data.keys(), key=lambda x: short_labels[x])
        labels = [short_labels[faction] for faction in factions]
        
        # Store faction member counts during data processing
        # This is calculated in the process_data_for_graphs method
        faction_member_counts = {}
        faction_data = {}
        
        # Calculate actual member counts for each faction and category
        for faction_name in factions:
            # Count members in each faction
            faction_members = 0
            for member_id, member_data in self.all_data.items():
                if member_data.get("faction_name") == faction_name:
                    faction_members += 1
            
            faction_member_counts[faction_name] = faction_members
            
            # Calculate raw counts from percentages
            high_pct = data[faction_name]["high"]
            mid_high_pct = data[faction_name]["mid_high"]
            mid_low_pct = data[faction_name]["mid_low"]
            low_pct = data[faction_name]["low"]
            
            # Convert percentages to actual counts
            faction_data[faction_name] = {
                "high": round(high_pct * faction_members / 100),
                "mid_high": round(mid_high_pct * faction_members / 100),
                "mid_low": round(mid_low_pct * faction_members / 100),
                "low": round(low_pct * faction_members / 100)
            }
        
        # Get absolute counts for each category
        high_data = [faction_data[faction]["high"] for faction in factions]
        mid_high_data = [faction_data[faction]["mid_high"] for faction in factions]
        mid_low_data = [faction_data[faction]["mid_low"] for faction in factions]
        low_data = [faction_data[faction]["low"] for faction in factions]
        
        # Set width of bars
        barWidth = 0.7
        
        # Create positions
        r = np.arange(len(labels))
        
        # Set color gradient: green (good) to red (bad)
        color_high = '#27ae60'      # Dark Green for ≥3 Xanax/Day (top) - BEST
        color_mid_high = '#2ecc71'  # Light Green for 2.5-3 Xanax/Day
        color_mid_low = '#f39c12'   # Orange for 2-2.5 Xanax/Day
        color_low = '#e74c3c'       # Red for <2 Xanax/Day (bottom) - WORST
        
        # REVERSED STACKING ORDER:
        # Bottom red layer - <2 Xanax/Day (BAD)
        low_bars = ax.bar(r, low_data, width=barWidth, color=color_low, 
                        edgecolor='#505050', linewidth=0.8, label='<2 Xanax/Day', zorder=3)
        
        # Orange layer - 2-2.5 Xanax/Day
        mid_low_bars = ax.bar(r, mid_low_data, bottom=low_data, width=barWidth, 
                            color=color_mid_low, edgecolor='#505050', linewidth=0.8, 
                            label='2-2.5 Xanax/Day', zorder=3)
        
        # Light green layer - 2.5-3 Xanax/Day
        mid_low_bottom = [low_data[i] + mid_low_data[i] for i in range(len(low_data))]
        mid_high_bars = ax.bar(r, mid_high_data, bottom=mid_low_bottom, width=barWidth, 
                        color=color_mid_high, edgecolor='#505050', linewidth=0.8, 
                        label='2.5-3 Xanax/Day', zorder=3)
        
        # Dark green top layer - ≥3 Xanax/Day (GOOD)
        mid_high_bottom = [low_data[i] + mid_low_data[i] + mid_high_data[i] for i in range(len(low_data))]
        high_bars = ax.bar(r, high_data, bottom=mid_high_bottom, width=barWidth, 
                    color=color_high, edgecolor='#505050', linewidth=0.8, 
                    label='≥3 Xanax/Day', zorder=3)
        
        # Add faction labels with styling
        ax.set_xticks(r)
        ax.set_xticklabels(labels, fontsize=11, color='#303030', fontweight='bold')
        
        # Function to add centered labels with a minimum size check
        def add_label(x, bottom, height, label):
            if height > 0:  # Only add label if there are members in this category
                center_y = bottom + height/2
                ax.text(x, center_y, str(label), 
                    ha='center', va='center', color='white', 
                    fontweight='bold', fontsize=12)
        
        # Add value labels on bars - showing actual counts
        for i in range(len(r)):
            # Add low data values (bottom red layer)
            add_label(r[i], 0, low_data[i], low_data[i])
            
            # Add mid-low data values (orange layer)
            add_label(r[i], low_data[i], mid_low_data[i], mid_low_data[i])
            
            # Add mid-high data values (light green layer)
            add_label(r[i], low_data[i] + mid_low_data[i], mid_high_data[i], mid_high_data[i])
            
            # Add high data values (top dark green layer)
            add_label(r[i], low_data[i] + mid_low_data[i] + mid_high_data[i], high_data[i], high_data[i])
        
        # Create legend without white background box
        legend_labels = ['≥3 Xanax/Day', '2.5-3 Xanax/Day', '2-2.5 Xanax/Day', '<2 Xanax/Day']
        legend_colors = [color_high, color_mid_high, color_mid_low, color_low]
        
        # Place colored boxes and labels directly without background rectangle
        box_width = 0.04
        box_spacing = 0.23
        box_y = 1.045
        
        for i, (color, label) in enumerate(zip(legend_colors, legend_labels)):
            # Add colored box
            ax.add_patch(plt.Rectangle(
                (0.17 + i * box_spacing, box_y), box_width, 0.03,
                facecolor=color,
                edgecolor='#505050',
                transform=ax.transAxes,
                clip_on=False,
                zorder=11
            ))
            
            # Add label text next to box
            ax.text(
                0.17 + i * box_spacing + box_width + 0.01, box_y + 0.015,
                label,
                transform=ax.transAxes,
                ha='left', va='center',
                fontsize=10, color='#303030',
                zorder=11
            )
        
        # Add title centered above the legend
        fig.suptitle('Xanax Usage Distribution', 
                    fontsize=18, 
                    y=0.98, 
                    color='#303030', 
                    fontweight='bold')
        
        # Format y-axis to show actual member counts (0-100)
        # Calculate the maximum total members for any faction
        max_members = max([sum([high_data[i], mid_high_data[i], mid_low_data[i], low_data[i]]) for i in range(len(factions))])
        
        # Round up to next 10 for cleaner y-axis (cap at 100)
        y_max = min(100, ((max_members + 9) // 10) * 10)
        
        # Set y-axis ticks at regular intervals
        y_ticks = np.linspace(0, y_max, 6)  # 6 tick marks
        ax.set_yticks(y_ticks)
        ax.set_yticklabels([str(int(y)) for y in y_ticks], fontsize=9)
        
        # Set y-axis range from 0 to max members (capped at 100)
        ax.set_ylim(0, y_max)
        
        # Add grid
        ax.grid(True, color='white', linestyle='-', linewidth=1, alpha=1, zorder=0)
        
        # Clean up spines
        for spine in ax.spines.values():
            spine.set_color('#a0a0a0')
            spine.set_linewidth(0.8)
        
        # Add subtitle at the bottom (updated to reflect counts, not percentages)
        ax.text(
            0.5, -0.09, 
            "Number of faction members by daily Xanax consumption",
            transform=ax.transAxes,
            ha='center', va='center',
            fontsize=10, color='#505050'
        )
        
        # Adjust figure layout
        plt.subplots_adjust(bottom=0.15, top=0.85)
        
        # Save to bytes buffer
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=120, bbox_inches='tight')
        buf.seek(0)
        plt.close(fig)
        
        return discord.File(buf, filename="xanax_distribution.png")

async def daily_update_loop(channel_id):
    """Continuous loop that ensures only one update per 24 hours."""
    update_tracking_file = "daily_update_timestamp.json"

    # Initialize with current time on first run to establish the update cycle
    current_time = datetime.now()
    with open(update_tracking_file, 'w') as f:
        json.dump({'last_update': current_time.isoformat()}, f)
    
    # Wait a full 24 hours before first update
    print(f"Initial embed created. Waiting 24 hours until first scheduled update.")
    await asyncio.sleep(24 * 60 * 60)

    while True:
        try:
            # Gather new data
            print("Beginning scheduled 24-hour update...")
            new_data = await gather_monthly_tables_data(None)  # No interaction needed
            
            # Generate new XLSX report
            new_xlsx_generator = XLSXReportGenerator(new_data, days=30)

            # Create new embed & view
            new_view = PaginatedFactionView(client, new_data, new_xlsx_generator)
            
            # Use the XLSX data for the embed to ensure consistency
            new_embed = await create_combined_embed_from_xlsx(new_xlsx_generator)

            # Get the channel
            channel = client.get_channel(channel_id)
            if channel is None:
                print("❌ Error: Channel not found.")
                await asyncio.sleep(60 * 60)  # Wait an hour before retrying
                continue

            global embed_message_id
            # Delete previous embed if it exists
            if embed_message_id:
                try:
                    old_message = await channel.fetch_message(embed_message_id)
                    await old_message.delete()
                except Exception as e:
                    print(f"⚠️ Could not delete old embed: {e}")

            # Send new embed
            new_message = await channel.send(embed=new_embed, view=new_view)
            embed_message_id = new_message.id

            # Update the timestamp file
            current_time = datetime.now()
            with open(update_tracking_file, 'w') as f:
                json.dump({'last_update': current_time.isoformat()}, f)

            print("✅ Daily update completed successfully.")

            # Wait exactly 24 hours before next update
            await asyncio.sleep(24 * 60 * 60)

        except Exception as e:
            print(f"❌ Error in daily update loop: {e}")
            # Wait a bit before retrying in case of temporary error
            await asyncio.sleep(60 * 60)  # Wait an hour before retrying


########################################################################################################################

async def on_message(message):
    print(f"Message received: {message.content}")
    await client.process_commands(message)

################### Discord Server Tokens ###################################


#client.run("discord token") #Test Environment
client.run("discord token") #Production
