// SPDX-License-Identifier: EUPL-1.2
const path = require('path')
const appId = 'leafplant'

module.exports = {
	entry: {
		main: { import: path.join(__dirname, 'src', 'main.js'), filename: appId + '-main.js' },
		leaves: { import: path.join(__dirname, 'src', 'leaves.js'), filename: appId + '-leaves.js' },
	},
}
