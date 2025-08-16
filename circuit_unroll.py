import re
import copy
from collections import deque, defaultdict
import os

# Getting the info of circuit from netlist (.benchfile)
script_dir = os.path.dirname(os.path.abspath(__file__))
bench_filename = os.path.join(script_dir, 'test.bench')
with open(bench_filename, 'r') as file:
    gate_descriptions = file.read()

# Now file_content contains the contents of the .bench file
print(f"uploaded file is: {gate_descriptions}")

inputs = []
outputs = []
flip_flops = []

#below function will create dictionary of circuit elements
def create_dictionary(gate_descriptions):
    circuit = {}
    lines = gate_descriptions.strip().split('\n')
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue  

        if line.startswith("INPUT"):
            gate = line[6:-1]  
            inputs.append(gate)
            circuit[gate] = []  

        elif line.startswith("OUTPUT"):
            gate = line[7:-1]  
            outputs.append(gate)
            circuit[gate] = []  

        elif "=" in line:
            gate, expression = line.split("=", 1)
            gate = gate.strip() 
            expression = expression.strip()  
            
            # Remove NOT, AND, OR, NAND, NOR from the expression and find dependencies
            dependencies = []
            for op in ["NOT", "AND", "OR", "DFF"]:
                if op in expression:
                    # Split by the operator and extract the gate names
                    sub_expressions = expression.split(op)
                    for sub_exp in sub_expressions[1:]:  # Ignore the first split part
                        start_index = sub_exp.index("(") + 1
                        end_index = sub_exp.index(")")
                        dep_gates = sub_exp[start_index:end_index].split(",")
                        dependencies.extend([dep.strip() for dep in dep_gates])
                    if op in ["DFF"]:
                        flip_flops.append(gate)
            
            # Assign dependencies to the circuit
            circuit[gate.strip()] = dependencies
    
    return circuit, inputs, outputs, flip_flops

circuit, inputs, outputs, flip_flops = create_dictionary(gate_descriptions)

#below is to create graph of the circuit
# we will need this graph along with circuit in order to find sequencial depth
class Graph:
    def __init__(self):
        self.graph = {}  

    def add_node(self, node):
        if node not in self.graph:
            self.graph[node] = []  

    def add_edge(self, from_node, to_node):
        self.add_node(from_node)  
        self.add_node(to_node)    
        self.graph[to_node].append(from_node)  #

    def dfs(self, start_node, visited=None):
        if visited is None:
            visited = set()  
        visited.add(start_node)
        print(start_node)  
        # Recursively visit all adjacent nodes (dependencies)
        for neighbor in self.graph.get(start_node, []):
            if neighbor not in visited:  # Proceed only if not visited
                self.dfs(neighbor, visited)
    
    def __str__(self):    #String representation of the graph for debugging.
        return "\n".join(f"{node} -> {neighbors}" for node, neighbors in self.graph.items())

# Create an instance of the Graph class
circuit_graph = Graph()
for gate, input_list in circuit.items():
    for input_gate in input_list:
        circuit_graph.add_edge(gate, input_gate)

#find sequencial depth for specific target input
def dfs_depth_specific_input(graph, start_gate, target_inputs, depth=0, ff=0, visited=None, path=None, results=None):
    if visited is None:
        visited = set()  
    if path is None:
        path = []  
    if results is None:
        results = {}  

    # Mark the current gate as visited and update the path
    visited.add(start_gate)
    path.append(start_gate)

    # If the current gate is a target input, update results if needed
    if start_gate in target_inputs:
        if start_gate not in results or results[start_gate][0] < ff:
            results[start_gate] = (ff, list(path))  

    # Visit all gates that this gate depends on
    for input_gate in graph.graph.get(start_gate, []):
        if input_gate not in visited:  
            # Check if the current gate is a flip-flop
            if start_gate in flip_flops:
                dfs_depth_specific_input(graph, input_gate, target_inputs, depth + 1, ff + 1, visited, path, results)
            else:
                dfs_depth_specific_input(graph, input_gate, target_inputs, depth + 1, ff, visited, path, results)

    # Backtrack: remove the current gate from visited and path
    visited.remove(start_gate)
    path.pop()

    return results

def count_unrollments(inputs, outputs):
    final_results = {}
    final_max_ff = 0

    for input_gate in inputs:
        results = dfs_depth_specific_input(circuit_graph, input_gate, outputs)
        final_results[input_gate] = results

    # Print the results for each output gate (for debugging purposes)
    for input_gate, results in final_results.items():
        print(f"Results for {input_gate}:")
        for output_gate, (max_ff, path) in results.items():
            print(f"        Max Flip-Flops to {output_gate}: {max_ff}, \n           Path: {' -> '.join(path)}")
            final_max_ff = max(final_max_ff, max_ff)

    print(f"\nFinal Amount of Times to Unroll: {2*final_max_ff}")
    return 2*final_max_ff+1

num_unrolls = count_unrollments(inputs, outputs)

#number of unrollments calculation is done now
#now we will unroll circuit
def unroll_circuit(gate_descriptions, num_unrolls):
    gates, output_gates, input_gates = parse_gate_descriptions(gate_descriptions)
    
    unrolled_circuit = []
    output_vector = []  
    input_vector = [] 
    
    for i in range(num_unrolls):
        new_gates = copy.deepcopy(gates)
        # Remove flip-flops from the copy and update wire connections
        remove_flip_flops(new_gates, i, unrolled_circuit)
        # Update gate numbers to reflect unroll iteration
        updated_gates = update_gate_numbers(new_gates, i)
        unrolled_circuit.extend(updated_gates)
        # Add the updated outputs to the output vector
        for output in output_gates:
            output_gate_name = f"{output}_{i}"
            output_vector.append(output_gate_name)
        for input in input_gates:
            input_gate_name = f"{input}_{i}"
            input_vector.append(input_gate_name)
    
    return unrolled_circuit, output_vector, input_vector

# Function to parse the gate descriptions and extract output gates
def parse_gate_descriptions(gate_descriptions):
    gates = []
    output_gates = []
    input_gates = []
    for line in gate_descriptions.splitlines():
        if line.strip():
            if line.startswith('OUTPUT'):
                output_match = re.match(r'OUTPUT\((\w+)\)', line.strip())
                if output_match:
                    output_gates.append(output_match.group(1))
            if line.startswith('INPUT'):
                input_match = re.match(r'INPUT\((\w+)\)', line.strip())
                if input_match:
                    input_gates.append(input_match.group(1))
            else:
                gate = parse_gate_line(line.strip())
                if gate:  
                    gates.append(gate)
    return gates, output_gates, input_gates

# Function to parse a single gate line (more flexible with gate names)
def parse_gate_line(line):
    match = re.match(r'(\w+)\s*=\s*(\w+)\(([^)]+)\)', line)
    if match:
        gate_name = match.group(1)
        gate_type = match.group(2)
        gate_inputs = match.group(3).split(',')
        return {'name': gate_name, 'type': gate_type, 'inputs': [inp.strip() for inp in gate_inputs]}
    return None

# Function to remove flip-flops and replace with direct connections
def remove_flip_flops(gates, unroll_iteration, previous_gates):
    for gate in gates:
        if gate['type'] == 'DFF':  # Ensure gate is not None
            # Find the output gate from the previous unroll iteration
            if unroll_iteration > 0:
                prev_output_gate = find_previous_output_gate(previous_gates, gate['inputs'][0], unroll_iteration - 1)
                if prev_output_gate:
                    gate['inputs'] = [prev_output_gate]  
            gate['type'] = 'BUFFER'  # Replace flip-flop with buffer

# Function to find the previous output gate in the previous unroll iteration
def find_previous_output_gate(previous_gates, input_gate_name, prev_iteration):
    prev_input_gate = f"{input_gate_name}_{prev_iteration}"
    for gate in previous_gates:
        if gate['name'] == prev_input_gate:
            return prev_input_gate
    return None

# Function to update gate numbers and input/output references for each unroll
def update_gate_numbers(gates, unroll_iteration):
    updated_gates = []
    for gate in gates:
        new_gate = copy.deepcopy(gate)
        new_gate['name'] += f"_{unroll_iteration}"
        if gate['type'] == 'BUFFER':
            # For buffer gates, inputs should be from the previous iteration (i-1)
            # this is bcoz buffer gates are made from flipflops
            if unroll_iteration==0:
                new_gate['inputs'] = ["X" for _ in gate['inputs']]
            else:
                new_gate['inputs'] = [f"{inp}_{unroll_iteration - 1}" if inp.isalpha() else f"{inp}" for inp in gate['inputs']]
        else:
            # For other gates, inputs should be from the current iteration (i)
            new_gate['inputs'] = [f"{inp}_{unroll_iteration}" for inp in gate['inputs']]        
        updated_gates.append(new_gate)
    return updated_gates


# Function to format the unrolled circuit back to the original string format
def format_unrolled_circuit(unrolled_circuit):
    formatted_circuit = []
    for gate in unrolled_circuit:
        inputs = ', '.join(gate['inputs'])
        formatted_line = f"{gate['name']} = {gate['type']}({inputs})"
        formatted_circuit.append(formatted_line)
    return formatted_circuit


unrolled_circuit, output_vector, input_vector = unroll_circuit(gate_descriptions, num_unrolls)


formatted_circuit = format_unrolled_circuit(unrolled_circuit)

"""
script_dir = os.path.dirname(os.path.abspath(__file__))
output_filename = os.path.join(script_dir, 'unroll_output_test.bench')
with open(output_filename, 'w') as file:
    for line in formatted_circuit:
        file.write(line + "\n")"""

# Print the output vector
print("\nOutput Vector:")
print(output_vector)
print("\nInput Vector:")
print(input_vector)
print(unrolled_circuit)

#For PODEM code, we need to convert this output to new format compatible with PODEM code
def format_gate_inputs(inputs):
    return ' '.join(inputs)

def map_gate_names(gate_name, gate_type, gate_index, num_inputs):
    gate_type_map = {
        'NOT': f"not{gate_index}",
        'BUFFER': f"buf{gate_index}",
        'AND': f"and{num_inputs}_{gate_index}",
        'OR': f"or{num_inputs}_{gate_index}",
        'NAND': f"nand{num_inputs}_{gate_index}",
        'NOR': f"nor{num_inputs}_{gate_index}"
    }
    return gate_type_map.get(gate_type, f"{gate_type.lower()}{gate_index}")

def convert_to_new_format(unrolled_circuit):
    formatted_circuit = []
    gate_count = 1  

    for gate in unrolled_circuit:
        num_inputs = len(gate['inputs'])
        gate_name = map_gate_names(gate['name'], gate['type'], gate_count, num_inputs)
        gate_inputs = format_gate_inputs(gate['inputs'])
        formatted_line = f"{gate_name} {gate['name']} {gate_inputs}"
        formatted_circuit.append(formatted_line)
        
        gate_count += 1  
    
    return formatted_circuit


formatted_circuit_new = convert_to_new_format(unrolled_circuit)

output_file_new = os.path.join(script_dir, 'unrolled_circuit.bench')
with open(output_file_new, 'w') as file:
    # Adding relevant variables at top
    file.write(f"input_vector = {input_vector}\n")
    file.write(f"output_vector = {output_vector}\n")
    file.write(f"num_unrolls = {num_unrolls}\n\n")
    for line in formatted_circuit_new:
        file.write(line + "\n")

# Print the circuit
for line in formatted_circuit_new:
    print(line)
