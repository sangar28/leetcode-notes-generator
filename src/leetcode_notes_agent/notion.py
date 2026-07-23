"""Notion integration for publishing generated notes."""

from datetime import datetime

from notion_client import Client
from notion_client.errors import APIResponseError, RequestTimeoutError

from .config import settings
from .note_generator import GeneratedNotes, UserSolutionType
from .dry_run_formatter import DryRunFormatter


class NotionAuthenticationError(Exception):
    """Raised when authentication to Notion fails."""

    pass


class NotionDatabaseNotFoundError(Exception):
    """Raised when the specified database cannot be found."""

    pass


class NotionConnectionError(Exception):
    """Raised when a connection error occurs with Notion API."""

    pass


class NotionClient:
    """Client for interacting with Notion database."""

    def __init__(self) -> None:
        """Initialize NotionClient with credentials from config."""
        self.token: str = settings.NOTION_TOKEN
        self.database_id: str = settings.NOTION_DATABASE_ID
        self.client: Client = Client(auth=self.token)
        
        # Format database ID with dashes if it doesn't have them
        if len(self.database_id) == 32 and '-' not in self.database_id:
            self.database_id = f"{self.database_id[0:8]}-{self.database_id[8:12]}-{self.database_id[12:16]}-{self.database_id[16:20]}-{self.database_id[20:32]}"

    def test_connection(self) -> bool:
        """
        Verify that the configured database exists and is accessible.

        Returns:
            True if the connection succeeds.

        Raises:
            NotionAuthenticationError: If the token is invalid.
            NotionDatabaseNotFoundError: If the database cannot be found.
            NotionConnectionError: If a network or unexpected API error occurs.
        """
        try:
            # Attempt to retrieve the database to verify it exists
            self.client.databases.retrieve(database_id=self.database_id)
            return True
        except APIResponseError as e:
            if e.status == 401:
                raise NotionAuthenticationError(
                    "Invalid Notion token. Please check your NOTION_TOKEN."
                ) from e
            elif e.status == 404:
                raise NotionDatabaseNotFoundError(
                    f"Database not found. Please check your NOTION_DATABASE_ID: {self.database_id}"
                ) from e
            else:
                error_msg = str(e) if hasattr(e, "message") is False else e.message
                raise NotionConnectionError(
                    f"Notion API error: {error_msg}"
                ) from e
        except RequestTimeoutError as e:
            raise NotionConnectionError(
                "Connection timeout. Please check your internet connection."
            ) from e
        except Exception as e:
            raise NotionConnectionError(
                f"Unexpected error connecting to Notion: {str(e)}"
            ) from e

    def save_notes(self, notes: GeneratedNotes) -> str:
        """
        Save generated notes to Notion by creating or updating a page.

        This is the primary public method for saving notes to the database.

        Args:
            notes: The generated notes to save.

        Returns:
            The ID of the created or updated page.

        Raises:
            NotionConnectionError: If the operation fails.
        """
        problem_number = int(notes.problem_information.problem_number)
        
        # Search for existing page
        existing_page_id = self._find_existing_page(problem_number)
        
        if existing_page_id:
            # Update existing page
            self._update_page(existing_page_id, notes)
            return existing_page_id
        else:
            # Create new page
            new_page_id = self._create_page(notes)
            return new_page_id

    def _find_existing_page(self, problem_number: int) -> str | None:
        """
        Search the database for a page with the given problem number.

        Args:
            problem_number: The LeetCode problem number to search for.

        Returns:
            The Notion page ID if found, None otherwise.

        Raises:
            NotionConnectionError: If the search fails.
        """
        try:
            # Search across all pages for the problem number
            response = self.client.search(
                query=str(problem_number),
                filter={"property": "object", "value": "page"},
                sort={"direction": "descending", "timestamp": "last_edited_time"},
            )

            # Filter results to only include pages in our database
            for result in response.get("results", []):
                if result.get("parent", {}).get("database_id") == self.database_id:
                    # Check if page has Problem Number property and verify match
                    try:
                        page = self.client.pages.retrieve(result["id"])
                        properties = page.get("properties", {})
                        
                        # If Problem Number property exists, verify it matches
                        if "Problem Number" in properties:
                            prop_value = properties["Problem Number"].get("number")
                            if prop_value == problem_number:
                                return result["id"]
                        else:
                            # If Problem Number property doesn't exist, check page title
                            # The page title should contain the problem number
                            title_prop = properties.get("Name", {})
                            if title_prop.get("type") == "title":
                                title_content = title_prop.get("title", [])
                                if title_content and str(problem_number) in title_content[0].get("text", {}).get("content", ""):
                                    return result["id"]
                    except Exception:
                        # Skip pages we can't retrieve
                        continue

            return None
        except APIResponseError as e:
            error_msg = str(e) if hasattr(e, "message") is False else e.message
            raise NotionConnectionError(
                f"Failed to search database: {error_msg}"
            ) from e
        except RequestTimeoutError as e:
            raise NotionConnectionError(
                "Search request timeout. Please check your internet connection."
            ) from e
        except Exception as e:
            raise NotionConnectionError(
                f"Unexpected error during search: {str(e)}"
            ) from e

    def _create_page(self, notes: GeneratedNotes) -> str:
        """
        Create a new page in the database with the given notes.

        Args:
            notes: The generated notes containing problem information.

        Returns:
            The ID of the newly created page.

        Raises:
            NotionConnectionError: If page creation fails.
        """
        try:
            problem_info = notes.problem_information

            # Build the page properties
            # Only include properties that exist in the database
            properties = {
                "Name": {
                    "title": [{"text": {"content": problem_info.problem_name}}]
                },
            }

            # Attempt to add additional properties if they exist in the database
            properties = {
        "Name": {
            "title": [
                {
                    "text": {
                        "content": problem_info.problem_name
                    }
                }
            ]
        },
        "Problem Number": {
            "number": int(problem_info.problem_number)
        },
        "Difficulty": {
            "select": {
                "name": problem_info.difficulty
            }
        },
        "Topics": {
            "multi_select": [
                {"name": topic}
                for topic in problem_info.topics
            ]
        },
        "Leetcode URL": {
            "url": problem_info.leetcode_url
        },
        "Date Solved": {
            "date": {
                "start": datetime.now().strftime("%Y-%m-%d")
            }
        }
    }            
            # Create the page
            response = self.client.pages.create(
                parent={"database_id": self.database_id},
                properties=properties,
                children=self._build_blocks(notes),
            )
            page = self.client.pages.retrieve(response["id"])
            

            return response["id"]
        except APIResponseError as e:
            error_msg = str(e) if hasattr(e, "message") is False else e.message
            raise NotionConnectionError(
                f"Failed to create page: {error_msg}"
            ) from e
        except RequestTimeoutError as e:
            raise NotionConnectionError(
                "Page creation timeout. Please check your internet connection."
            ) from e
        except Exception as e:
            raise NotionConnectionError(
                f"Unexpected error during page creation: {str(e)}"
            ) from e

    def _build_blocks(self, notes: GeneratedNotes) -> list:
        """
        Build a list of Notion blocks from the generated notes.

        Args:
            notes: The generated notes to convert into Notion blocks.

        Returns:
            A list of Notion block dictionaries in the specified order.
        """
        blocks = []
        problem_info = notes.problem_information
        
        # Problem Information heading
        blocks.append(self._heading_1_block("📌 Problem Information"))

        problem_text = (
            f"🎯 Problem: {problem_info.problem_name}\n\n"
            f"⭐ Difficulty: {problem_info.difficulty}\n\n"
            f"🏷️ Topics: {' • '.join(problem_info.topics)}"
        )

        blocks.append(self._callout_block(problem_text, "📘"))

        # # Problem Statement heading
        # blocks.append(self._heading_1_block("Problem Statement"))

        # Problem details paragraph
        blocks.append(self._heading_1_block("Problem Statement"))
        blocks.append(self._paragraph_block(notes.problem.problem_statement))
        
        blocks.append(self._heading_1_block("🧪 Examples"))

        for example in notes.problem.examples:
            blocks.append(self._callout_block(example, "🧪"))

        # Constraints heading
        blocks.append(self._heading_1_block("⚠️ Constraints"))

        for constraint in notes.problem.constraints:
            blocks.append(self._callout_block(constraint,"📌"))

        # Intuition heading
        blocks.append(self._heading_1_block("🧠 Intuition"))
        blocks.append(self._callout_block(notes.intuition,"💡"))


       # Brute Force
        blocks.append(self._heading_1_block("🐢 Brute Force"))
        blocks.append({"object": "block", "type": "divider", "divider": {}})

        blocks.append(self._heading_2_block("💡 Idea"))
        blocks.append(self._paragraph_block(notes.brute_force.idea))
        blocks.append({"object": "block", "type": "divider", "divider": {}})

        blocks.append(self._heading_2_block("📝 Algorithm"))
        algorithm_steps = notes.brute_force.algorithm.splitlines()

        for step in algorithm_steps:
            step = step.strip()

            if not step:
                continue

            if ". " in step:
                step = step.split(". ", 1)[1]

            blocks.append(self._numbered_list_block(step))
            
        # java code for bruteforce
        if notes.user_solution_type is UserSolutionType.BRUTE_FORCE:
            blocks.append(self._code_block(notes.java_solution))
        else:
            blocks.append(self._code_block(notes.brute_force.java_code))
        # dry run bruteforce 
        blocks.append({"object": "block", "type": "divider", "divider": {}})
        blocks.append(self._heading_2_block("🔍 Dry Run"))
      
        iterations = DryRunFormatter.split_iterations(notes.brute_force.dry_run)

        for index, iteration in enumerate(iterations):

            blocks.append(self._code_block(iteration))

            if index != len(iterations) - 1:
                blocks.append(self._paragraph_block("⬇️"))
        # time complexity brueforce
        blocks.append({"object": "block", "type": "divider", "divider": {}})
        blocks.append(self._heading_2_block("📊 Complexity Analysis"))
        blocks.append(
            self._paragraph_block(
                f"⏱️ Time : {notes.brute_force.time_complexity}\n\n"
                f"💾 Space : {notes.brute_force.space_complexity}"
            )
        )

        # Optimal Approach 
        blocks.append({"object": "block", "type": "divider", "divider": {}})
        blocks.append(self._heading_1_block("🚀 Optimal"))
        blocks.append(self._heading_2_block("💡 Idea"))
        blocks.append(self._paragraph_block(notes.optimal.idea))
        blocks.append(self._heading_2_block("📝 Algorithm"))

        optimal_algorithm_steps = notes.optimal.algorithm.splitlines()

        for step in optimal_algorithm_steps:
            step = step.strip()

            if not step:
                continue

            if ". " in step:
                step = step.split(". ", 1)[1]

            blocks.append(self._numbered_list_block(step))
            
        # java code for optimal approach
        blocks.append(self._heading_2_block("☕ Java Code"))

        if notes.user_solution_type is UserSolutionType.OPTIMAL:
            blocks.append(self._code_block(notes.java_solution))
        else:
            blocks.append(self._code_block(notes.optimal.java_code))
        

        # Dry Run optimal
        blocks.append({"object": "block", "type": "divider", "divider": {}})
        blocks.append(self._heading_1_block("Dry Run"))

        iterations = DryRunFormatter.split_iterations(notes.optimal.dry_run)

        for index, iteration in enumerate(iterations):

            blocks.append(self._code_block(iteration))

            if index != len(iterations) - 1:
                blocks.append(self._paragraph_block("⬇️"))
        # time complexity optimal      
        blocks.append({"object": "block", "type": "divider", "divider": {}})
        blocks.append(self._heading_2_block("📊 Complexity Analysis"))
        blocks.append(
            self._paragraph_block(
                f"⏱️ Time : {notes.optimal.time_complexity}\n\n"
                f"💾 Space : {notes.optimal.space_complexity}"
            )
        )

        # Common Mistakes heading
        blocks.append({"object": "block", "type": "divider", "divider": {}})
        blocks.append(self._heading_1_block("⚠️ Common Mistakes"))
        for mistake in notes.common_mistakes:
            blocks.append(self._callout_block(mistake,"❌"))

        # Key Takeaways heading
        blocks.append({"object": "block", "type": "divider", "divider": {}})
        blocks.append(self._heading_1_block("🎯 Key Takeaways"))
        for takeaway in notes.key_takeaways:
            blocks.append(self._callout_block(takeaway,"✅"))

        if notes.user_solution_type in {
            UserSolutionType.SUBOPTIMAL,
            UserSolutionType.INCORRECT,
        }:
            blocks.append({"object": "block", "type": "divider", "divider": {}})
            blocks.append(self._heading_1_block("☕ My Java Solution"))
            blocks.append(self._code_block(notes.java_solution))

        return blocks

    @staticmethod
    def _heading_1_block(text: str) -> dict:
        """Create a heading 1 block."""
        return {
            "object": "block",
            "type": "heading_1",
            "heading_1": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            },
        }

    @staticmethod
    def _paragraph_block(text: str) -> dict:
        """Create a paragraph block."""
        return {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            },
        }
        
    @staticmethod
    def _code_block(code: str, language: str = "java") -> dict:
        """Create a Notion code block."""
        return {
            "object": "block",
            "type": "code",
            "code": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": code
                        }
                    }
                ],
                "language": language,
            },
        }

    @staticmethod
    def _bulleted_list_block(text: str) -> dict:
        """Create a bulleted list block."""
        return {
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": text}}]
            },
        }
    def _numbered_list_block(self, text: str) -> dict:
        """Create a numbered list item."""

        return {
        "object": "block",
        "type": "numbered_list_item",
        "numbered_list_item": {
            "rich_text": [
                {
                    "type": "text",
                    "text": {
                        "content": text
                    }
                }
            ]
        }
    }
    def _callout_block(self, text: str, emoji: str = "💡") -> dict:
        """Create a Notion callout block."""

        return {
            "object": "block",
            "type": "callout",
            "callout": {
                "icon": {
                    "type": "emoji",
                    "emoji": emoji
                },
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": text
                        }
                    }
                ]
            }
        }
    def _heading_2_block(self, text: str) -> dict:
        """Create a level-2 heading block."""

        return {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": text
                        }
                    }
                ]
            }
        }

    def _update_page(self, page_id: str, notes: GeneratedNotes) -> None:
        try:
            problem_info = notes.problem_information

            # Update the database properties
            self.client.pages.update(
                page_id=page_id,
                properties={
                    "Name": {
                        "title": [
                            {
                                "text": {
                                    "content": problem_info.problem_name
                                }
                            }
                        ]
                    },
                    "Problem Number": {
                        "number": int(problem_info.problem_number)
                    },
                    "Difficulty": {
                        "select": {
                            "name": problem_info.difficulty
                        }
                    },
                    "Topics": {
                        "multi_select": [
                            {"name": topic}
                            for topic in problem_info.topics
                        ]
                    },
                    "Leetcode URL": {
                        "url": problem_info.leetcode_url
                    },
                    "Date Solved": {
                        "date": {
                            "start": datetime.now().strftime("%Y-%m-%d")
                        }
                    },
                },
            )
            
    
            
            
    

        # Get the current page to retrieve its blocks
            page = self.client.blocks.children.list(block_id=page_id)
            current_blocks = page.get("results", [])

            # Delete all existing blocks
            for block in current_blocks:
                self.client.blocks.delete(block_id=block["id"])

            # Generate new blocks
            new_blocks = self._build_blocks(notes)

            # Add the new blocks to the page
            for block in new_blocks:
                self.client.blocks.children.append(
                    block_id=page_id,
                    children=[block]
                )

        except APIResponseError as e:
            error_msg = str(e) if hasattr(e, "message") is False else e.message
            raise NotionConnectionError(
                f"Failed to update page: {error_msg}"
            ) from e
        except RequestTimeoutError as e:
            raise NotionConnectionError(
                "Page update timeout. Please check your internet connection."
            ) from e
        except Exception as e:
            raise NotionConnectionError(
                f"Unexpected error during page update: {str(e)}"
            ) from e
