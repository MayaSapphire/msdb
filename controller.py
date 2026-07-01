import rolegenerator, roles
roleList = rolegenerator.returnRoleList(8)
roleList.sort(key=lambda role: role().subalignment)

import game
game = game.Game()
for looper in range(8):
    game.addPlayer()

import roledistributor
roledistributor.distributeRoles(roleList, game.playerList)
