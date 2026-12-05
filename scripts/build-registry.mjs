import {spawnSync} from 'node:child_process';
const r=spawnSync('python3',['scripts/workbench.py','build','knowledge.json','--output','.'],{stdio:'inherit'});process.exit(r.status??1);
