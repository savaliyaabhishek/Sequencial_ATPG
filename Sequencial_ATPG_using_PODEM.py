import os
import copy

# Path to the unrolled circuit file
script_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(script_dir, 'unrolled_circuit.bench')

# Variables to store the extracted values
input_vector = None
output_vector = None
num_unrolls = None

# Reading the .bench file
with open(file_path, 'r') as file:
    # Read the first three lines to get the variables
    input_vector_line = file.readline().strip()
    output_vector_line = file.readline().strip()
    num_unrolls_line = file.readline().strip()

    # Extracting the values from the lines and cleaning them up
    input_vector = input_vector_line.split('=')[1].strip().replace('[', '').replace(']', '').replace("'", "").split(',')
    output_vector = output_vector_line.split('=')[1].strip().replace('[', '').replace(']', '').replace("'", "").split(',')
    num_unrolls = int(num_unrolls_line.split('=')[1].strip())  # Assuming it's an integer

    # Remove any extra spaces around the elements
    input_vector = [item.strip() for item in input_vector]
    output_vector = [item.strip() for item in output_vector]

    # Skip any empty line
    file.readline()  # This skips the empty line between variables and the circuit

    # Reading the rest of the circuit
    l = []
    for line in file:
        l.append(line.strip() + '\n')


# Append 'X' five times to the input_vector list
# These are PPIs from the timestep -1, we'll treat them as dont care
input_vector.extend(['X'])

def read_netlist():
    device_id=0;
    for i in range (0, len(l)):
        temp=l[i]
        temp_str=''
        device=[]
        if(temp=='\n'):
            continue
        else:
            device.append(device_id) #id
            device_id=device_id+1
        flag=0;
        z=len(temp)
        w=temp[len(temp)-1]
        for j in range (0, len(temp)):
            ewc=temp[j]
            if (j==len(temp)-1):
                if (temp[j] != ' ' or temp[j] == '\n'):
                    if(temp_str):
                        device.append(temp_str)
                        temp_str=''
                else:
                    if(temp_str):
                        device.append(temp_str)
                        temp_str=''
            elif (temp[j] !=' '):
                temp_str = temp_str + temp[j]
            else:
                if(temp_str):
                    device.append(temp_str)
                temp_str=''
        netlist.append(device)
        
def convert_netlist():
    
    temp=1
    node_old =[]
    node_new =[]
    input_mapping = {}
    output_mapping = {}

    for i in range(0, len(netlist)):
      if netlist[i][1][:5] == 'and2_':
          netlist[i][1] = 3  # AND gate with 2 inputs
      elif netlist[i][1][:5] == 'and3_':
          netlist[i][1] = 11  # AND gate with 3 inputs 
      elif netlist[i][1][:5] == 'and4_':
          netlist[i][1] = 12  # AND gate with 4 inputs 
      elif netlist[i][1][:3] == 'not':
          netlist[i][1] = 1  # NOT gate
      elif netlist[i][1][:6] == 'nand4_':
          netlist[i][1] = 8  # NAND gate with 4 inputs
      elif netlist[i][1][:6] == 'nand3_':
          netlist[i][1] = 13  # NAND gate with 3 inputs 
      elif netlist[i][1][:6] == 'nand2_':
          netlist[i][1] = 5  # NAND gate with 2 inputs
      elif netlist[i][1][:4] == 'or2_':
          netlist[i][1] = 4  # OR gate with 2 inputs
      elif netlist[i][1][:4] == 'or3_':
          netlist[i][1] = 14  # OR gate with 3 inputs 
      elif netlist[i][1][:4] == 'or4_':
          netlist[i][1] = 15  # OR gate with 4 inputs 
      elif netlist[i][1][:5] == 'nor2_':
          netlist[i][1] = 6  # NOR gate with 2 inputs
      elif netlist[i][1][:5] == 'nor3_':
          netlist[i][1] = 16  # NOR gate with 3 inputs 
      elif netlist[i][1][:5] == 'nor4_':
          netlist[i][1] = 17  # NOR gate with 4 inputs 
      elif netlist[i][1][:5] == 'xor2_':
          netlist[i][1] = 9  # XOR gate
      elif netlist[i][1][:6] == 'xnor2_':
          netlist[i][1] = 10  # XNOR gate
      elif netlist[i][1][:3] == 'buf':
          netlist[i][1] = 2  # BUFFER gate

       # Replace input and output references in the netlist with numerical identifiers
      for j in range(2, len(netlist[i])):
            if netlist[i][j] in input_vector:
                if netlist[i][j] not in input_mapping:
                    input_mapping[netlist[i][j]] = temp
                    ins.append(temp)  
                    node_old.append(netlist[i][j])
                    node_new.append(temp)
                    netlist[i][j] = temp
                    temp += 1
                else:
                    netlist[i][j] = input_mapping[netlist[i][j]]

            elif netlist[i][j] in output_vector:
                if netlist[i][j] not in output_mapping:
                    output_mapping[netlist[i][j]] = temp
                    outs.append(temp)  
                    node_old.append(netlist[i][j])
                    node_new.append(temp)
                    netlist[i][j] = temp
                    temp += 1
                else:
                    netlist[i][j] = output_mapping[netlist[i][j]]

            else:
                match = 0
                for k in range(len(node_old)):
                    if netlist[i][j] == node_old[k]:
                        match = 1
                        break

                if match:
                    netlist[i][j] = node_new[k]
                else:
                    node_old.append(netlist[i][j])
                    node_new.append(temp)
                    netlist[i][j] = temp
                    temp += 1

    for i in range(0, len(node_old)):
        temp2 = []
        temp2.append(node_old[i])
        temp2.append(node_new[i])
        node_map.append(temp2)
    return (temp -1)

def values_initial (no_nodes):
# we will use -5 for don't care, hence intializing everything with -5
    for i in range (0, no_nodes+1):
        node_values.append(-5)

def nand_out(o,i1,i2,g):
    
    if (g==0):
        if(o == -5):
            i1= i1 ;
            i2= i2;
            o=o;
        elif(o == 0):
            i1 = 1; i2 = 1;
        elif(o == 1):
            if (i1 == 1):
                i2= 0;
            elif(i2 == 1):
                    i1= 0;
            elif (i1== 0):
                i2= i2;
            elif (i2== 0):
                i1= i1;
            else:
                i1=0;
                i2=0;


    else:
        if(i1 == -5 and i2 == -5):
            o =-5;
        else:
            o1 = (i1*i2) ;
            if(abs(o1)>1):
                o = -5;
            else:
                o = int(not(o1));
    return[o,i1,i2]

def not_out(o,i1,g):
    if(g==0):
        if(o==-5):
            i1 = -5;
        else:
            i1 = int(not(o))
    else:
        if(i1==-5):
            o = -5;
        else:
            o = int(not(i1));
    return[o,i1]

def and_out(o,i1,i2,g):
    if (g==0):
        if(o == -5):
            i1= i1 ;
            i2= i2;
            o=o;
        elif(o == 1):
            i1 = 1; i2 = 1;
        elif(o == 0):
            if (i1 == 1):
                i2= 0;
            elif(i2 == 1):
                    i1= 0;
            elif(i1== 0):
                i2= i2;
            elif(i2== 0):
                i1= i1;
            else:
                i1=0;
                i2=0;
    else:
        if(i1 == -5 and i2 == -5):
            o =-5;
        else:
            o1 = (i1*i2) ;
            if(abs(o1)>1):
                o = -5;
            else:
                o = o1;
    return[o,i1,i2]

def nand_3input(o, i1, i2, i3, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            i3 = i3
            o = o
        elif o == 0:
            i1 = 1
            i2 = 1
            i3 = 1
        elif o == 1:
            if i1 == 1 and i2 == 1 :
                i3 = 0
            elif i1 == 1 and i3 == 1:
                i2 = 0
            elif i2 == 1 and i3 == 1:
                i1 = 0
            elif i1 == 0:
                i2 = i2
                i3 = i3
            elif i2 == 0:
                i1 = i1
                i3 = i3
            elif i3 == 0:
                i1 = i1
                i2 = i2
            else:
                i1 = 0
                i2 = 0
                i3 = 0    
            
    else:
        if (i1 == -5 or i2 == -5 or i3 == -5) and (i1 * i2 * i3 != 0):
            o = -5
        else:
            o1 = (i1 * i2 * i3 )
            if abs(o1) > 1:
                o = -5
            else:
                o = int(not(o1))
    return [o, i1, i2, i3]

def and_3input(o, i1, i2, i3, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            i3 = i3
            o = o
        elif o == 1:
            i1 = 1
            i2 = 1
            i3 = 1
        elif o == 0:
            if i1 == 1 and i2 == 1 :
                i3 = 0
            elif i1 == 1 and i3 == 1:
                i2 = 0
            elif i2 == 1 and i3 == 1:
                i1 = 0
            elif i1 == 0:
                i2 = i2
                i3 = i3
                i4 = i4
            elif i2 == 0:
                i1 = i1
                i3 = i3
                i4 = i4
            elif i3 == 0:
                i1 = i1
                i2 = i2
                i4 = i4
            elif i4 == 0:
                i1 = i1
                i2 = i2
                i3 = i3
            else:
                i1 = 0
                i2 = 0
                i3 = 0
                i4 = 0
    else:
        if (i1 == -5 or i2 == -5 or i3 == -5) and (i1 * i2 * i3 != 0):
            o = -5
        else:
            o1 = (i1 * i2 * i3 )
            if abs(o1) > 1:
                o = -5
            else:
                o = int(o1)
    return [o, i1, i2, i3]
    
def nand_4input(o, i1, i2, i3, i4, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            i3 = i3
            i4 = i4
            o = o
        elif o == 0:
            i1 = 1
            i2 = 1
            i3 = 1
            i4 = 1
        elif o == 1:
            if i1 == 1 and i2 == 1 and i3 == 1:
                i4 = 0
            elif i1 == 1 and i2 == 1 and i4 == 1:
                i3 = 0
            elif i1 == 1 and i3 == 1 and i4 == 1:
                i2 = 0
            elif i2 == 1 and i3 == 1 and i4 == 1:
                i1 = 0
            elif i1 == 0:
                i2 = i2
                i3 = i3
                i4 = i4
            elif i2 == 0:
                i1 = i1
                i3 = i3
                i4 = i4
            elif i3 == 0:
                i1 = i1
                i2 = i2
                i4 = i4
            elif i4 == 0:
                i1 = i1
                i2 = i2
                i3 = i3
            else:
                i1 = 0
                i2 = 0
                i3 = 0
                i4 = 0
    else:
        if (i1 == -5 or i2 == -5 or i3 == -5 or i4 == -5) and (i1 * i2 * i3 * i4 != 0):
            o = -5
        else:
            o1 = (i1 * i2 * i3 * i4)
            if abs(o1) > 1:
                o = -5
            else:
                o = int(not(o1))
    return [o, i1, i2, i3, i4]

def and_4input(o, i1, i2, i3, i4, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            i3 = i3
            i4 = i4
            o = o
        elif o == 1:
            i1 = 1
            i2 = 1
            i3 = 1
            i4 = 1
        elif o == 0:
            if i1 == 1 and i2 == 1 and i3 == 1:
                i4 = 0
            elif i1 == 1 and i2 == 1 and i4 == 1:
                i3 = 0
            elif i1 == 1 and i3 == 1 and i4 == 1:
                i2 = 0
            elif i2 == 1 and i3 == 1 and i4 == 1:
                i1 = 0
            elif i1 == 0:
                i2 = i2
                i3 = i3
                i4 = i4
            elif i2 == 0:
                i1 = i1
                i3 = i3
                i4 = i4
            elif i3 == 0:
                i1 = i1
                i2 = i2
                i4 = i4
            elif i4 == 0:
                i1 = i1
                i2 = i2
                i3 = i3
            else:
                i1 = 0
                i2 = 0
                i3 = 0
                i4 = 0
    else:
        if (i1 == -5 or i2 == -5 or i3 == -5 or i4 == -5) and (i1 * i2 * i3 * i4 != 0):
            o = -5
        else:
            o1 = (i1 * i2 * i3 * i4)
            if abs(o1) > 1:
                o = -5
            else:
                o = int(o1)
    return [o, i1, i2, i3, i4]

def or_out(o, i1, i2, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            o = o
        elif o == 0:
            i1 = 0
            i2 = 0
        elif o == 1:
            if i1 == 0:
                i2 = 1
            elif i2 == 0:
                i1 = 1
            elif i1 == 1:
                i2 = i2
            elif i2 == 1:
                i1 = i1
            else:
                i1 = 1
                i2 = 1
    else:
        if i1 == -5 and i2 == -5:
            o = -5
        elif i1 == -5 and i2 == 1:
            o = 1
        elif i1 == 1 and i2 == -5:
            o = 1
        else:
            o1 = int(i1 + i2);
            if(abs(o1)>1):
                o = -5;
            else:
                o = o1;
    return [o, i1, i2]

def nor_out(o, i1, i2, g):
    if g == 0:  # Unchanged state
        if o == -5:
            i1 = i1
            i2 = i2
            o = o
        elif o == 1:
            i1 = 0
            i2 = 0
        elif o == 0:
            if i1 == 0:
                i2 = 1
            elif i2 == 0:
                i1 = 1
            elif i1 == 1:
                i2 = i2
            elif i2 == 1:
                i1 = i1
            else:
                i1 = 1
                i2 = 1
    else:  # Active state
        if i1 == -5 and i2 == -5:
            o = -5
        elif i1 == -5 and i2 == 1:
            o = 0
        elif i1 == 1 and i2 == -5:
            o = 0
        else:
            o1 = (i1 or i2)
            o2 = int(not o1)
            if(abs(o1)>1):
                o = -5;
            else:
                o = o1;
    return [o, i1, i2]

def xor_out(o, i1, i2, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            o = o
        elif o == 0:
            if i1 == 0:
               i2 = 0
            elif i2 == 0:
               i1 = 0
            elif i1 == 1:
              i2 = 1
            elif i2 == 1:
              i1 = 1
            else:
               i1 = 1
               i2 = 1
        elif o == 1:
            if i1 == 0:
                i2 = 1
            elif i2 == 0:
                i1 = 1
            elif i1 == 1:
                i2 = 0
            elif i2 == 1:
                i1 = 0
            else:
                i1 = 0
                i2 = 1
    else:
        if i1 == -5 or i2 == -5:
            o = -5
        else:
            o1 = int(i1) ^ int(i2)  # Compute XOR logic
            if abs(o1) > 1:
                o = -5
            else:
                o = o1
    return [o, i1, i2]

def xnor_out(o, i1, i2, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            o = o
        elif o == 1:
            if i1 == 0:
               i2 = 0
            elif i2 == 0:
               i1 = 0
            elif i1 == 1:
              i2 = 1
            elif i2 == 1:
              i1 = 1
            else:
               i1 = 1
               i2 = 1
        elif o == 0:
            if i1 == 0:
                i2 = 1
            elif i2 == 0:
                i1 = 1
            elif i1 == 1:
                i2 = 0
            elif i2 == 1:
                i1 = 0
            else:
                i1 = 0
                i2 = 1
    else:
        if i1 == -5 or i2 == -5:
            o = -5
        else:
            o1 = int(i1) ^ int(i2)  # Compute XOR logic
            if abs(o1) > 1:
                o = -5
            else:
                o = int(not o1)
    return [o, i1, i2]

def buf_out(o,i1,g):
    if(g==0):
        if(o==-5):
            i1 = -5;
        else:
            i1 = o
    else:
        if(i1==-5):
            o = -5;
        else:
            o = i1;
    return[o,i1]

def or_3input(o, i1, i2, i3, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            i3 = i3
            o = o
        elif o == 0:
            i1 = 0
            i2 = 0
            i3 = 0
        elif o == 1:
            if i1 == 0 and i2 == 0:
                i3 = 1
            elif i1 == 0 and i3 == 0:
                i2 = 1
            elif i2 == 0 and i3 == 0:
                i1 = 1
            elif i1 == 1:
                i2 = i2
                i3 = i3
            elif i2 == 1:
                i1 = i1
                i3 = i3
            elif i3 == 1:
                i1 = i1
                i2 = i2
            else:
                i1 = 1
                i2 = 1
                i3 = 1
    else:
        if (i1 == -5 or i2 == -5 or i3 == -5):
            if (i1 == 1 or i2 == 1 or i3 == 1):
                o = 1
            else:
                o = -5
        else:
            o1 = (i1 or i2 or i3)
            if abs(o1) > 1:
                o = -5
            else:
                o = int(o1)
    return [o, i1, i2, i3]

def nor_3input(o, i1, i2, i3, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            i3 = i3
            o = o
        elif o == 1:
            i1 = 0
            i2 = 0
            i3 = 0
        elif o == 0:
            if i1 == 0 and i2 == 0:
                i3 = 1
            elif i1 == 0 and i3 == 0:
                i2 = 1
            elif i2 == 0 and i3 == 0:
                i1 = 1
            elif i1 == 1:
                i2 = i2
                i3 = i3
            elif i2 == 1:
                i1 = i1
                i3 = i3
            elif i3 == 1:
                i1 = i1
                i2 = i2
            else:
                i1 = 1
                i2 = 1
                i3 = 1
    else:
        if (i1 == -5 or i2 == -5 or i3 == -5):
            if (i1 == 1 or i2 == 1 or i3 == 1):
                o = 0
            else:
                o = -5
        else:
            o1 = (i1 or i2 or i3)
            if abs(o1) > 1:
                o = -5
            else:
                o = int(not(o1))
    return [o, i1, i2, i3]

def or_4input(o, i1, i2, i3, i4, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            i3 = i3
            i4 = i4
            o = o
        elif o == 0:
            i1 = 0
            i2 = 0
            i3 = 0
            i4 = 0
        elif o == 1:
            if i1 == 0 and i2 == 0 and i4 == 0:
                i3 = 1
            elif i1 == 0 and i3 == 0 and i4 == 0:
                i2 = 1
            elif i2 == 0 and i3 == 0 and i4 == 0:
                i1 = 1
            elif i2 == 0 and i3 == 0 and i1 == 0:
                i4 = 1    
            elif i1 == 1:
                i2 = i2
                i3 = i3
                i4 = i4
            elif i2 == 1:
                i1 = i1
                i3 = i3
                i4 = i4
            elif i3 == 1:
                i1 = i1
                i2 = i2
                i4 = i4
            elif i4 == 1:
                i1 = i1
                i2 = i2
                i3 = i3
            else:
                i1 = 1
                i2 = 1
                i3 = 1
                i4 = 1
    else:
        if (i1 == -5 or i2 == -5 or i3 == -5 or i4 == -5):
            if (i1 == 1 or i2 == 1 or i3 == 1 or i4 == 1):
                o = 1
            else:
                o = -5
        else:
            o1 = (i1 or i2 or i3 or i4)
            if abs(o1) > 1:
                o = -5
            else:
                o = int(o1)
    return [o, i1, i2, i3, i4]

def nor_4input(o, i1, i2, i3, i4, g):
    if g == 0:
        if o == -5:
            i1 = i1
            i2 = i2
            i3 = i3
            i4 = i4
            o = o
        elif o == 1:
            i1 = 0
            i2 = 0
            i3 = 0
            i4 = 0
        elif o == 0:
            if i1 == 0 and i2 == 0 and i4 == 0:
                i3 = 1
            elif i1 == 0 and i3 == 0 and i4 == 0:
                i2 = 1
            elif i2 == 0 and i3 == 0 and i4 == 0:
                i1 = 1
            elif i2 == 0 and i3 == 0 and i1 == 0:
                i4 = 1    
            elif i1 == 1:
                i2 = i2
                i3 = i3
                i4 = i4
            elif i2 == 1:
                i1 = i1
                i3 = i3
                i4 = i4
            elif i3 == 1:
                i1 = i1
                i2 = i2
                i4 = i4
            elif i4 == 1:
                i1 = i1
                i2 = i2
                i3 = i3
            else:
                i1 = 1
                i2 = 1
                i3 = 1
                i4 = 1           
    else: 
        if (i1 == -5 or i2 == -5 or i3 == -5 or i4 == -5):
            if (i1 == 1 or i2 == 1 or i3 == 1 or i4 == 1):
                o = 0
            else:
                o = -5
        else:
            o1 = (i1 or i2 or i3 or i4)
            if abs(o1) > 1:
                o = -5
            else:
                o = int(not(o1))
    return [o, i1, i2, i3, i4]

def Type(V, row):
    g = 0  
    row_update = copy.deepcopy(row)  

    if V == -5:
        print('Value of V is not allowed')
    else:
        gate_type = int(row[1])  # Extract the gate type 
        if gate_type == 1:  # NOT gate
            row_update[2:5] = not_out(V, row[3], g)
        elif gate_type == 3:  # AND gate with 2 inputs
            row_update[2:5] = and_out(V, row[3], row[4], g)
        elif gate_type == 11:  # AND gate with 3 inputs
            row_update[2:6] = and_3input(V, row[3], row[4], row[5], g)
        elif gate_type == 12:  # AND gate with 4 inputs
            row_update[2:7] = and_4input(V, row[3], row[4], row[5], row[6], g)
        elif gate_type == 5:  # NAND gate with 2 inputs
            row_update[2:5] = nand_out(V, row[3], row[4], g)
        elif gate_type == 13:  # NAND gate with 3 inputs
            row_update[2:6] = nand_3input(V, row[3], row[4], row[5], g)
        elif gate_type == 8:  # NAND gate with 4 inputs
            row_update[2:7] = nand_4input(V, row[3], row[4], row[5], row[6], g)
        elif gate_type == 4:  # OR gate with 2 inputs
            row_update[2:5] = or_out(V, row[3], row[4], g)
        elif gate_type == 14:  # OR gate with 3 inputs
            row_update[2:6] = or_3input(V, row[3], row[4], row[5], g)
        elif gate_type == 15:  # OR gate with 4 inputs
            row_update[2:7] = or_4input(V, row[3], row[4], row[5], row[6], g)
        elif gate_type == 6:  # NOR gate with 2 inputs
            row_update[2:5] = nor_out(V, row[3], row[4], g)
        elif gate_type == 16:  # NOR gate with 3 inputs
            row_update[2:6] = nor_3input(V, row[3], row[4], row[5], g)
        elif gate_type == 17:  # NOR gate with 4 inputs
            row_update[2:7] = nor_4input(V, row[3], row[4], row[5], row[6], g)
        elif gate_type == 9:  # XOR gate
            row_update[2:5] = xor_out(V, row[3], row[4], g)
        elif gate_type == 10:  # XNOR gate
            row_update[2:5] = xnor_out(V, row[3], row[4], g)
        elif gate_type == 2:  # BUFFER gate
            row_update[2:5] = buf_out(V, row[3], g)


    return row_update

def update_rowvalues(device_id):
    rowvector=[]
    rowvector.append(device_id)
    rowvector.append(netlist[device_id][1])

    for i in range (2, len(netlist[device_id])):
        rowvector.append(node_values[netlist[device_id][i]])

    return rowvector

def backtrace(nG, nV):
    for i in range (0,len(netlist)):
        if ( int(netlist[i][2]) == nG):
            row_values = update_rowvalues(i)
            row_v = Type(nV,row_values)

            for j in range (0, len(row_v)-3):

                g = int(netlist[i][3+j]) ;
                v = row_v[3+j];
                m =  [g,v]
                print(f"appending {m} in  the stack")
                stack_G.append(m)
                
def objective(nG, nV):
    isPI=0
    while(nV !=-5 and isPI == 0):

        for i in range (0, len(ins)):
            if (nG == ins[i]):
                isPI=1
                break
        if (isPI==1):
            return (nG, nV)
        else:
            backtrace(nG,nV)

            if(stack_G):
                (nG,nV) = stack_G.pop()
            #isPI=0

    return (nG, nV)                
  
def type_imply(row_imply):
    g = 1  # Indicates an active state for the gate operation
    row_update = copy.deepcopy(row_imply)  # Create a copy of the input row to update
    temp = int(row_imply[1])  # Extract the gate type from the second element

    if temp == 1:  # NOT gate
        [row_update[2], row_update[3]] = not_out(row_update[2], row_imply[3], g)
    elif temp == 3:  # AND gate with 2 inputs
        [row_update[2], row_update[3], row_update[4]] = and_out(row_update[2], row_imply[3], row_imply[4], g)
    elif temp == 11:  # AND gate with 3 inputs
        [row_update[2], row_update[3], row_update[4], row_update[5]] = and_3input(row_update[2], row_imply[3], row_imply[4], row_imply[5], g)
    elif temp == 12:  # AND gate with 4 inputs
        [row_update[2], row_update[3], row_update[4], row_update[5], row_update[6]] = and_4input(row_update[2], row_imply[3], row_imply[4], row_imply[5], row_imply[6], g)
    elif temp == 5:  # NAND gate with 2 inputs
        [row_update[2], row_update[3], row_update[4]] = nand_out(row_update[2], row_imply[3], row_imply[4], g)
    elif temp == 13:  # NAND gate with 3 inputs
        [row_update[2], row_update[3], row_update[4], row_update[5]] = nand_3input(row_update[2], row_imply[3], row_imply[4], row_imply[5], g)
    elif temp == 8:  # NAND gate with 4 inputs
        [row_update[2], row_update[3], row_update[4], row_update[5], row_update[6]] = nand_4input(row_update[2], row_imply[3], row_imply[4], row_imply[5], row_imply[6], g)
    elif temp == 4:  # OR gate with 2 inputs
        [row_update[2], row_update[3], row_update[4]] = or_out(row_update[2], row_imply[3], row_imply[4], g)
    elif temp == 14:  # OR gate with 3 inputs
        [row_update[2], row_update[3], row_update[4], row_update[5]] = or_3input(row_update[2], row_imply[3], row_imply[4], row_imply[5], g)
    elif temp == 15:  # OR gate with 4 inputs
        [row_update[2], row_update[3], row_update[4], row_update[5], row_update[6]] = or_4input(row_update[2], row_imply[3], row_imply[4], row_imply[5], row_imply[6], g)
    elif temp == 6:  # NOR gate with 2 inputs
        [row_update[2], row_update[3], row_update[4]] = nor_out(row_update[2], row_imply[3], row_imply[4], g)
    elif temp == 16:  # NOR gate with 3 inputs
        [row_update[2], row_update[3], row_update[4], row_update[5]] = nor_3input(row_update[2], row_imply[3], row_imply[4], row_imply[5], g)
    elif temp == 17:  # NOR gate with 4 inputs
        [row_update[2], row_update[3], row_update[4], row_update[5], row_update[6]] = nor_4input(row_update[2], row_imply[3], row_imply[4], row_imply[5], row_imply[6], g)
    elif temp == 9:  # XOR gate
        [row_update[2], row_update[3], row_update[4]] = xor_out(row_update[2], row_imply[3], row_imply[4], g)
    elif temp == 10:  # XNOR gate
        [row_update[2], row_update[3], row_update[4]] = xnor_out(row_update[2], row_imply[3], row_imply[4], g)
    elif temp == 2:  # BUFFER gate
        [row_update[2], row_update[3]] = buf_out(row_update[2], row_imply[3], g)

    return row_update
  
def NCV(gate_type):  
    #Returns the non-controlling value for a given gate type.
    if gate_type == 3:  # AND gate
        return 1
    elif gate_type == 5 or gate_type == 8:  # NAND gates (2-input and 4-input)
        return 1
    elif gate_type == 4:  # OR gate
        return 0
    elif gate_type == 6:  # NOR gate
        return 0
    elif gate_type == 9:  # XOR gate
        return 0  # XOR gate ( 0 XOR X = X)
    elif gate_type == 10:  # XNOR gate
        return 1  # (1 XNOR X = X)   
    elif gate_type == 1 or gate_type == 2:  # NOT or BUFFER gate
        return 0  # Treating buffer and NOT gates as passing the non-controlling value (0 or 1)
    
    return 0  # For any undefined gate types        

def cnctd_devices (c_Node):
    device_index = []
    for i in range (0,len(netlist)):
        for j in range(3,len(netlist[i])):
            if(c_Node == netlist[i][j]):
                device_index.append(i);

    return device_index
 
def create_devicemap():
    device_map.clear()  

    max_node = max([max(row[2:]) for row in netlist])

    for i in range(max_node + 1):
        device_map.append([])

    for i in range(max_node + 1):
        device_map[i] = cnctd_devices(i)

def imply_device(device_id):
    
    row_imply = update_rowvalues(device_id)
    row_update = type_imply(row_imply)
    node_values [netlist[device_id][2]] = row_update[2]
        
def imply(PI, PI_Value):
    count_OUT = []
    flag=0
    node_values[PI] = PI_Value
    device_connected_next = []
    while (len(count_OUT) != len(outs)):
        if(flag==0):
            flag = 1
            device_connected = cnctd_devices(PI)
            print(f"device_connected with {PI}: {device_connected}")
            for i in range (0, len(device_connected)):
                imply_device(device_connected[i])

        else:
            flag = flag +1
            device_connected = device_connected_next
            #print(f"device_connected_next for {PI} are: {device_connected} for flag = {flag}")
            device_connected_next = []

            for i in range(0, len(device_connected)):
                imply_device(device_connected[i])

        next_d = []
               
        for i in range (0, len(device_connected)):
                device_map_copy = copy.deepcopy(device_map)
                next_d = device_map_copy[netlist[device_connected[i]][2]]
                print(f"next gates for {device_connected[i]} is/are {next_d}")
                if (len(next_d)==0):
                    match_out = False
                    for i1 in range (0, len(count_OUT)):
                        if (count_OUT[i1] == device_connected[i]):
                            match_out = True
                            break
                    if (~match_out):
                        count_OUT.append(device_connected[i])

                if(next_d):
                        x = -1
                        while (len(next_d) > 0):
                            x = next_d.pop()
                            match_12 = False
                            for i2 in range(0, len(device_connected_next)):

                                if(x==device_connected_next[i2]):
                                    match_12 = True
                                    break
                            if(~match_12):
                                    device_connected_next.append(x)
         # Check if device_connected is empty after the iteration
        if len(device_connected) == 0:
            print("No more devices connected. Exiting loop.")
            break                                   

#main function implementing PODEM        
def main_podem(nG_C, nV):
    read_netlist()
    #print (f"netlist_original: {netlist}")
    no_nodes = convert_netlist()
    #print (f"netlist_encoded: {netlist}")
    create_devicemap()
    print (f"Gates Mapping:{device_map}")
    values_initial(no_nodes)
    nG = None 
    FL = None 
    print(f"node map: {node_map}")
    print(f"node values initial: {node_values}")
    for i in range(1, len(node_map)):
        if(nG_C == node_map[i][0]):
            nG = node_map[i][1]
            FL = node_map[i][1]
    if nG is None or FL is None:
        print(f"Error: Could not find node {nG_C} in node_map")
        return
    nV = int(not nV)
    (PI, PI_V) = objective(nG, nV)
    print(f"PI: {PI} ; and PV: {PI_V}")
    print(f"stack_G: {stack_G}")
    imply(PI, PI_V)
    print(f"node values after fault sensitization: {node_values}")
    print(f"stack_G: {stack_G}")
    while(node_values[FL] == -5):
        if(stack_G):
            (nG,nV) = stack_G.pop()
        else:
            print("Error")
            return
        (PI, PI_V) = objective(nG, nV)
        imply(PI, PI_V)
    print(f"node values after first fault propogation: {node_values}")
    k = 1
    variables_to_be_checked_next = [FL]
    while k != 0 :
      for v in variables_to_be_checked_next:
          print(f"checking for node: {v}")
          index_arr = cnctd_devices(v)
          k = len(index_arr)
          if(k==0):
              #exit when reach fault at primary output
              if (FV==node_values[FL] ):
                  print(f'Fault {(PI, PI_V)} is detectable')
              else:
                  print(f'Fault {(PI, PI_V)} is not detectable')    
          print(f"connected gates are: {index_arr}")
          variables_to_be_checked_next = []
          for j in range (0, len(index_arr)):
              count = 0 ;
              nc_value = NCV(int(netlist[index_arr[j]][1]))
              connected_in = netlist[index_arr[j]][3:len(netlist[index_arr[j]])]
              print(f"nodes that are going to get checked: {connected_in}")
              for p in connected_in:
                  if p != FL:
                      print(f"checking node: {p}")
                      print(f"node value: {node_values[p]}")
                      if node_values[p] == -5:
                          (PI, PI_V) = objective(p, nc_value)
                          imply(PI, PI_V)
                          if node_values[p] == nc_value:
                              count += 1
                      elif node_values[p] == nc_value:
                          count += 1
                      elif node_values[p] == (1 - nc_value):
                          print('Test not detected')
                          break
              variables_to_be_checked_next.append(netlist[index_arr[j]][2])  
              print(f"variables_to_be_checked_next: {variables_to_be_checked_next}")    
              print (' ')      
              if(count == (len(connected_in))-1):
                  #print('Fault is detectable')
                  print('Primary Input values are:')
                  for i in range (0, len(ins)):
                      if(node_values[ins[i]]==-5):
                          print ('Node',node_map[ins[i]][0]," ",'x')
                      else:
                          print ('Node',node_map[ins[i]][0]," ",node_values[ins[i]])
              else:
                  print(f'Fault {(PI, PI_V)} is not detectable')
    print(f"final node values: {node_values}")
    return (PI, PI_V)       
        
netlist = []
node_values = []
ins = []
outs = []
device_map = []
stack_G = []
node_map = [[]]
N = (num_unrolls - 1) / 2  

# Get Fault_Location and Fault_Value from user    #
user_input = input("Enter Fault Location (e.g., G1): ")
Fault_Location = f"{user_input}_{int(N)}"  # Convert to 'G1_N' or 'G3_N'
Fault_Value = int(input("Enter Fault Value (0 or 1): "))  


FL = Fault_Location
FV = Fault_Value

print('Fault Location:', Fault_Location)
print('Fault Value:', FV)
print(' ')

main_podem(FL, FV)

#Print test vector
print('Test Vector Found:')
print('Primary Input Values:')
for i in range(1,len(ins)):
    if node_values[ins[i]] == -5:
        print(f'Input {node_map[ins[i]][0]}: x')  
    else:
        print(f'Input {node_map[ins[i]][0]}: {node_values[ins[i]]}') 

# Print expected output value for the test vector
print('Expected Output Values for above test vector:')
for output in outs:  
    if node_values[output] == -5:
        print(f'Output {node_map[output][0]}: x')  
    else:
        print(f'Output {node_map[output][0]}: {node_values[output]}')  
