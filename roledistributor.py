from random import choice

def distributeRoles(roles, players):
    """
    Gives each player a role.
    
    Args:
        roles (list): List of roles that will spawn.
        players (list): List of players in the game.
    
    Returns: None
    
    Raises: ValueError if roles and players are not the same length."""

    # Each player with a role of UndefinedRole needs to be given a role.

