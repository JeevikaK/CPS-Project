"""Animate actual simulator traces for a safe encounter and a saved collision.

python -m aeb_falsification.visual_replay --failures experiment_results/final/runs/budget_100/failures.json --output experiment_results/final/replay.gif
"""
from __future__ import annotations
import argparse
import json
from dataclasses import asdict
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import numpy as np
from .models import Scenario, SimulationConfig
from .scenarios import sample_random_scenario
from .simulator import simulate


def create_replay(failures_path: Path, output: Path) -> None:
    data = json.loads(failures_path.read_text())
    config = SimulationConfig(**data['simulation'])
    collisions = [item for item in data['failures'] if item['outcome']['failure_type'] == 'collision']
    if not collisions:
        raise ValueError('The saved file contains no collisions')
    collision = max(collisions, key=lambda item: item['outcome']['impact_speed'])
    collision_scenario = Scenario(**collision['scenario'])
    for seed in range(10000, 11000):
        safe_scenario = sample_random_scenario(seed)
        safe = simulate(safe_scenario, config)
        if safe.failure_type is None:
            break
    else:
        raise ValueError('No safe comparison encounter found')
    scenarios = [safe_scenario, collision_scenario]
    results = [safe, simulate(collision_scenario, config)]
    fig, axes = plt.subplots(2, 2, figsize=(11, 6), gridspec_kw={'width_ratios': [1.5, 1]})
    artists = []
    fig.suptitle('AEB simulator replay | actual simulated trajectories', fontsize=15)
    for row, (scenario, result) in enumerate(zip(scenarios, results)):
        road, chart = axes[row]
        trace = result.trace
        road.axhline(0, color='#bdc7cf', lw=3, zorder=0)
        road.set_xlim(-3, max(float(trace.ego_position.max()), float(trace.pedestrian_position.max())) + 8)
        road.set_ylim(-1, 1)
        road.set_yticks([])
        road.set_xlabel('Position along road (m)')
        road.spines[['top', 'left', 'right']].set_visible(False)
        car, = road.plot([], [], '>', color='#377eb8', markersize=14, label='Vehicle')
        pedestrian, = road.plot([], [], 'o', color='#d45b45', markersize=9, label='Pedestrian')
        road.legend(loc='upper right', fontsize=8)
        label = road.text(.02, .80, '', transform=road.transAxes, fontsize=9)
        outcome = 'SAFE STOP / FOLLOW' if result.failure_type is None else 'COLLISION'
        road.set_title(f'{outcome} | friction {scenario.road_friction:.2f}, delay {scenario.sensor_delay:.2f} s', fontsize=10)
        chart.plot(trace.time, trace.true_distance, color='#bbc5ce', lw=1)
        chart.axhline(config.minimum_separation, color='#d45b45', ls='--', label='Safety limit (2 m)')
        line, = chart.plot([], [], color='#377eb8', lw=2)
        cursor = chart.axvline(0, color='#555555', lw=1)
        chart.set(xlabel='Time (s)', ylabel='True gap (m)', xlim=(0,config.horizon), ylim=(-1,max(trace.true_distance)*1.1))
        chart.legend(fontsize=8)
        chart.grid(alpha=.2)
        artists.append((car,pedestrian,label,line,cursor))
    fig.text(.5,.015,'Point-object model: pedestrian moves along the road. Marker sizes are illustrative. Collision traces freeze after contact.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.04,1,.94))
    frames = list(range(0,len(results[0].trace.time),2))
    if frames[-1] != len(results[0].trace.time)-1:
        frames.append(len(results[0].trace.time)-1)
    def update(index):
        for result, (car,pedestrian,label,line,cursor) in zip(results,artists):
            t=result.trace
            car.set_data([t.ego_position[index]],[0])
            pedestrian.set_data([t.pedestrian_position[index]],[0])
            mode=str(t.controller_mode[index]).replace('_',' ')
            label.set_text(f't = {t.time[index]:.1f} s | speed {t.ego_speed[index]*3.6:.1f} km/h\nGap {t.true_distance[index]:.1f} m | {mode}')
            line.set_data(t.time[:index+1],t.true_distance[:index+1])
            cursor.set_xdata([t.time[index],t.time[index]])
        return []
    output.parent.mkdir(parents=True,exist_ok=True)
    animation=FuncAnimation(fig,update,frames=frames,interval=100,blit=False)
    animation.save(output,writer=PillowWriter(fps=10))
    plt.close(fig)
    output.with_suffix('.json').write_text(json.dumps({'simulation':asdict(config),'examples':[{'scenario':asdict(s),'failure_type':r.failure_type,'impact_speed_kmh':r.impact_speed*3.6} for s,r in zip(scenarios,results)]},indent=2)+'\n')
    print(f'Saved replay: {output}')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--failures',type=Path,required=True)
    parser.add_argument('--output',type=Path,default=Path('aeb_replay.gif'))
    args=parser.parse_args()
    create_replay(args.failures,args.output)

if __name__=='__main__':
    main()
