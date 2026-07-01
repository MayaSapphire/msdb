from random import randint

BASE = 100

class RolesProb():
    def __init__(self, canSpawn: bool, role, returningRoleList, bias: int=0):
        self.canSpawn = canSpawn
        self.role = role
        timesRolled = 0
        self.bias = bias
        self.chance = (BASE + bias*50)/(timesRolled + 1)
        if self.role().unique and self.role in returningRoleList:
            self.canSpawn = False
        self.stack = None

    
def returnRoleList(numberOfPlayers: int) -> list:
    """Returns a list of roles.

    Args:
        numberOfPlayers (int): Number of players in the game.
        eligibleRoles (list): 

    Returns: List of roles spawning.
    """
    returningRoleList = []
    from roles import OFFICIAL_ROLE_LIST
    maxDataBreachers = round(numberOfPlayers / 4)
    spawnedDataBreachers = 0

    for num in range(numberOfPlayers):
        probList = []
        stack = 0
        for role in OFFICIAL_ROLE_LIST:
            roleProb = RolesProb(True, role, returningRoleList, bias=role().biases)
            if roleProb.canSpawn == False or (role().faction == "Data Breacher" and spawnedDataBreachers >= maxDataBreachers):
                continue
            stack = stack + roleProb.chance
            roleProb.stack = stack
            probList.append(roleProb)
        rand = randint(0,stack) # not sure if this should be from 0 to stack or from 1 to stack
        for role in probList:
            if role.stack < rand: continue # not sure if this should be > or >=
            returningRoleList.append(role.role)
            if role.role().faction == "Data Breacher": spawnedDataBreachers = spawnedDataBreachers + 1
            break
    return returningRoleList

            